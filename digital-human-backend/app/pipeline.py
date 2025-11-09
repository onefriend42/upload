import base64
from io import BytesIO
from typing import Any, Generator;
import requests
import json

import soundfile;
import librosa;

#from dialogbot import GPTBot;   #GPT
# 临时禁用 GPT-SoVITS 模块
# from app.GPT_SoVITS.audio_process_stream import get_streaming_tts_wav
# from .GPT_SoVITS.audio_process import get_tts_wav;  #语音输出
# from .post_process.audio.lip_sync import get_lip_sync_data;

from gpt.gpt import GPT;
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM;   #翻译
from transformers import pipeline;   #情感解析

from scipy.io.wavfile import write; #测试: 将每次语音生成结果保存到服务器根目录下

import numpy as np;

np.set_printoptions(edgeitems=3);

#按照输入->输出原则构建每个流水线

#默认参考音频路径
DEFAULT_REFER_AUDIO_PATH = './app/refer.wav';

sovits_refer_text = "你说得对,但是原神是由米哈游开发的一款全新开放世界冒险游戏。"
#sovits_refer_text = "你好啊旅行者,我是派蒙";
sovits_output_sampling_rate = 32000;

# GPT-SoVITS TTS 服务地址
TTS_SERVICE_URL = "http://localhost:5002";


#流水线类, 所有方法均为流水线中的一个步骤
class DHPipeline:

    #构造方法。用于初始化各个模型（保留GPT，禁用语音/翻译/情感模型）
    def __init__(self):
        print("正在初始化 DHPipeline...")
        
        # 初始化 GPT 模型
        try:
            self.gpt = GPT("qwen2.5:7b");  #GPT模型, 使用qwen2.5
            print("✓ GPT 模型加载成功")
        except Exception as e:
            print(f"✗ GPT 模型加载失败: {e}")
            self.gpt = None
        
        # 暂时禁用情感分析和翻译模型
        self.emotion_recoger = None
        self.translator = None
        self.translator_tokenizer = None
        
        # # 初始化情感分析模型（暂时禁用）
        # try:
        #     self.emotion_recoger = pipeline("text-classification",
        #                   model="j-hartmann/emotion-english-distilroberta-base",
        #                   return_all_scores=True);   #情感模型
        #     print("✓ 情感分析模型加载成功")
        # except Exception as e:
        #     print(f"✗ 情感分析模型加载失败: {e}")
        #     self.emotion_recoger = None
        
        # # 初始化翻译模型（暂时禁用）
        # try:
        #     self.translator = AutoModelForSeq2SeqLM.from_pretrained("Helsinki-NLP/opus-mt-zh-en");  #翻译模型
        #     self.translator_tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-zh-en");   #翻译模型的Tokenizer
        #     print("✓ 翻译模型加载成功")
        # except Exception as e:
        #     print(f"✗ 翻译模型加载失败: {e}")
        #     self.translator = None
        #     self.translator_tokenizer = None
        
        print("DHPipeline 初始化完成")

    #回复文字生成步骤(非流式传输)
    def step_get_text(self, text_input: str):
        if self.gpt is None:
            raise NotImplementedError("GPT 模型未加载")
        return self.gpt.answer_generate(text_input);

    #翻译回复文字步骤。由于情感分析模型需要英文, 而原始回复文字为中文, 因此需要此翻译步骤, 为后续情感分析做准备
    def step_get_translation(self, text_input: str):
        if self.translator is None or self.translator_tokenizer is None:
            # 翻译模型未加载，返回原文
            return text_input
        text_for_translation = [];
        text_for_translation.append(text_input);
        translated = self.translator.generate(
            **self.translator_tokenizer(text_input, return_tensors="pt", padding=True));
        translated_res = [self.translator_tokenizer.decode(t, skip_special_tokens=True) for t in translated][0];
        return translated_res;

    #情感分析步骤。获得六个维度的情感分数数值
    def step_get_emotion_score(self, text_input: str):
        if self.emotion_recoger is None:
            # 情感分析模型未加载，返回空结果
            return []
        return self.emotion_recoger(text_input);

    #语音生成步骤。调用 GPT-SoVITS TTS 服务生成语音
    def step_get_audio(self, voice_id: str, text_input: str, **kwargs):
        """
        调用 TTS 服务生成语音
        
        参数:
            voice_id: 声音ID（从 TTS 服务获取）
            text_input: 要合成的文本
            **kwargs: 其他参数（speed, top_k, top_p, temperature）
        
        返回:
            BytesIO: 音频数据流
        """
        try:
            # 构造请求数据
            request_data = {
                'text': text_input,
                'voice_id': voice_id,
                'text_language': kwargs.get('text_language', 'zh'),
                'speed': kwargs.get('speed', 1.0),
                'top_k': kwargs.get('top_k', 15),
                'top_p': kwargs.get('top_p', 1.0),
                'temperature': kwargs.get('temperature', 1.0)
            }
            
            # 调用 TTS 服务
            response = requests.post(
                f"{TTS_SERVICE_URL}/synthesize",
                json=request_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code != 200:
                error_detail = ""
                try:
                    error_detail = response.json()
                except:
                    error_detail = response.text
                print(f"❌ TTS 服务错误详情: {error_detail}")
                raise Exception(f"TTS 服务返回错误 {response.status_code}: {error_detail}")
            
            # 返回音频数据流
            audio_buffer = BytesIO(response.content)
            return audio_buffer
            
        except Exception as e:
            print(f"调用 TTS 服务失败: {e}")
            raise

    def step_get_lip_sync_data(self, sound_wav_data):
        raise NotImplementedError("GPT-SoVITS 嘴型同步功能已禁用")

    #调用此方法以执行流水线(不带语音)
    def generate_response(self, user_input: str):
        answer_result = self.step_get_text(user_input);
        translation_result = self.step_get_translation(answer_result);
        emotion_score_result = self.step_get_emotion_score(translation_result);
        return [answer_result, emotion_score_result];

    '''
    单独获取语音回复(由于技术原因, 目前不能将语音和其他数据一起发送;
    可选择流式传输和一次性传输两种方式。若为流式传输，则以字节流的形式返回；
    若为一次性传输，则以文件的形式返回)
    '''
    def generate_sound_response(self, voice_id: str, text: str, **kwargs):
        """
        生成语音（一次性）
        
        参数:
            voice_id: 声音ID
            text: 要合成的文本
            **kwargs: 其他参数
        
        返回:
            BytesIO: 音频数据流
        """
        audio_buffer = self.step_get_audio(voice_id, text, **kwargs);
        return audio_buffer;

    def generate_audio_response_streamed(self, voice_id: str, text: str, **kwargs):
        """
        生成语音（流式）
        将音频数据分块流式传输
        
        参数:
            voice_id: 声音ID
            text: 要合成的文本
            **kwargs: 其他参数
        
        生成器返回:
            bytes: 音频数据块
        """
        try:
            # 调用 TTS 服务
            audio_buffer = self.step_get_audio(voice_id, text, **kwargs)
            
            # 分块读取并流式返回
            audio_buffer.seek(0)
            chunk_size = 4096  # 4KB 块
            while True:
                chunk = audio_buffer.read(chunk_size)
                if not chunk:
                    break
                yield chunk
                
        except Exception as e:
            print(f"流式音频生成失败: {e}")
            raise

    #测试阶段: 按照原始格式向前端返回嘴型同步数据, 不做压缩处理
    def generate_sound_response_with_lip_sync(self, refer_wav_path, refer_text, text: str):
        print("path:" + refer_wav_path);
        wav, duration = self.step_get_audio(refer_wav_path, refer_text, text);
        wav_data = wav.read();
        base64_wav = base64.b64encode(wav_data).decode("utf-8");
        wav.seek(0);
        lip_sync_data = self.step_get_lip_sync_data(wav);
        return base64_wav, lip_sync_data, duration;

    #因为流式传输，暂时不调用流水线，直接返回原文
    def generate_response_streamed(self, user_input: str):
        answer_result = self.gpt.answer_generate_streamed_response(user_input);
        yield answer_result;

    #调用此方法以执行聊天(新流水线)
    def generate_chat_data(self, history: list):
        answer_result = self.gpt.answer_chat_response(history);
        answer_content = answer_result["content"];
        translation_result = self.step_get_translation(answer_content);
        emotion_score_result = self.step_get_emotion_score(translation_result);
        return [answer_result, emotion_score_result];

    def generate_chat_with_audio_streamed(self, history: list, voice_id: str, **kwargs):
        """
        流式聊天 + 流式语音合成
        整体流程：
        1. 大模型流式返回文本，立即显示给用户
        2. 按句子累积文本（遇到句号、问号、感叹号等分句）
        3. 每个完整句子立即生成语音并返回
        4. 流式返回：文本块 + 音频块（每个句子一个完整的 WAV）
        
        参数:
            history: 聊天历史
            voice_id: 声音ID
            **kwargs: TTS 参数
        
        生成器返回:
            dict: {
                'type': 'text' | 'audio' | 'complete',
                'data': 文本内容 或 完整音频数据（每个句子一个 WAV），
                'sentence': 对应的句子文本（仅 audio 类型）
            }
        """
        try:
            # 流式获取 GPT 回复
            text_buffer = ""
            sentence_delimiters = ['。', '！', '？', '；', '\n', '.', '!', '?', ';']
            
            # 获取流式文本
            print(f"[Pipeline] 📝 开始获取大模型流式回复...")
            for text_chunk in self.gpt.answer_chat_response_streamed(history):
                text_buffer += text_chunk
                print(f"[Pipeline] 📄 GPT 回复片段: {repr(text_chunk)}")
                
                # 立即返回文本块给前端（实时显示）
                yield {
                    'type': 'text',
                    'data': text_chunk
                }
                
                # 检查是否有完整的句子
                for delimiter in sentence_delimiters:
                    if delimiter in text_buffer:
                        # 分割出完整的句子
                        sentences = text_buffer.split(delimiter)
                        
                        # 处理除最后一个元素外的所有句子
                        for i in range(len(sentences) - 1):
                            sentence = sentences[i].strip() + delimiter
                            
                            if len(sentence.strip()) > 1:  # 至少有实际内容
                                # 生成该句子的语音
                                print(f"[Pipeline] 🎤 为句子生成语音: {sentence}")
                                print(f"[Pipeline]    使用 voice_id: {voice_id}")
                                
                                try:
                                    # 并行生成音频和表情
                                    print(f"[Pipeline] 🔄 开始并行处理：音频 + 表情")
                                    
                                    # 1. 生成音频
                                    audio_buffer = self.step_get_audio(voice_id, sentence, **kwargs)
                                    audio_buffer.seek(0)
                                    complete_audio_data = audio_buffer.read()
                                    print(f"[Pipeline] ✅ 句子语音生成完成，大小: {len(complete_audio_data)} bytes")
                                    
                                    # 2. 生成表情（调用情感分析服务）
                                    emotion_params = None
                                    try:
                                        print(f"[Pipeline] 😊 开始生成表情参数...")
                                        import requests
                                        response = requests.post(
                                            'http://localhost:4000/text-to-expression',
                                            json={'text': sentence},
                                            timeout=5
                                        )
                                        if response.ok:
                                            emotion_params = response.json()
                                            print(f"[Pipeline] ✅ 表情生成成功: {emotion_params}")
                                        else:
                                            print(f"[Pipeline] ⚠️ 表情服务返回错误: {response.status_code}")
                                    except Exception as emotion_error:
                                        print(f"[Pipeline] ⚠️ 表情生成失败（跳过）: {emotion_error}")
                                    
                                    # 返回音频数据
                                    yield {
                                        'type': 'audio',
                                        'data': complete_audio_data,
                                        'sentence': sentence
                                    }
                                    
                                    # 如果表情生成成功，返回表情数据
                                    if emotion_params:
                                        yield {
                                            'type': 'emotion',
                                            'data': emotion_params,
                                            'sentence': sentence
                                        }
                                    
                                except Exception as e:
                                    print(f"[Pipeline] 句子处理失败: {e}")
                                    import traceback
                                    traceback.print_exc()
                                    # 继续处理，不中断整个流程
                        
                        # 保留最后一个不完整的部分
                        text_buffer = sentences[-1]
                        break  # 只处理第一个匹配的分隔符
            
            # 处理最后剩余的文本（如果有）
            if text_buffer.strip():
                print(f"[Pipeline] 🎤 为最后文本生成语音: {text_buffer}")
                try:
                    # 1. 生成音频
                    audio_buffer = self.step_get_audio(voice_id, text_buffer, **kwargs)
                    audio_buffer.seek(0)
                    complete_audio_data = audio_buffer.read()
                    print(f"[Pipeline] ✅ 最后语音生成完成，大小: {len(complete_audio_data)} bytes")
                    
                    # 2. 生成表情
                    emotion_params = None
                    try:
                        print(f"[Pipeline] 😊 为最后文本生成表情参数...")
                        import requests
                        response = requests.post(
                            'http://localhost:4000/text-to-expression',
                            json={'text': text_buffer},
                            timeout=5
                        )
                        if response.ok:
                            emotion_params = response.json()
                            print(f"[Pipeline] ✅ 表情生成成功: {emotion_params}")
                    except Exception as emotion_error:
                        print(f"[Pipeline] ⚠️ 表情生成失败（跳过）: {emotion_error}")
                    
                    # 返回音频
                    yield {
                        'type': 'audio',
                        'data': complete_audio_data,
                        'sentence': text_buffer
                    }
                    
                    # 返回表情
                    if emotion_params:
                        yield {
                            'type': 'emotion',
                            'data': emotion_params,
                            'sentence': text_buffer
                        }
                    
                except Exception as e:
                    print(f"[Pipeline] 最后文本处理失败: {e}")
                    import traceback
                    traceback.print_exc()
            
            # 标记完成
            yield {
                'type': 'complete',
                'data': None
            }
            
        except Exception as e:
            print(f"[Pipeline] 流式聊天+语音生成失败: {e}")
            import traceback
            traceback.print_exc()
            raise