"""
GPT-SoVITS TTS Flask 服务
提供语音克隆训练（参考音频注册）和语音合成推理功能
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import json
import uuid
import librosa
import soundfile as sf
from io import BytesIO
from datetime import datetime
import sys

# 设置 torchaudio 后端为 soundfile，避免 torchcodec 依赖问题
os.environ['TORCHAUDIO_BACKEND'] = 'soundfile'

# 添加 GPT-SoVITS 模块路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 导入 GPT-SoVITS 核心函数
print("=" * 60)
print("正在初始化 GPT-SoVITS 模型...")
print("=" * 60)

try:
    # 导入配置
    import config as g_config
    
    # 设置必要的环境变量和参数
    os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
    
    # 导入核心模块（这会触发模型初始化）
    from api import (
        get_tts_wav, 
        change_gpt_sovits_weights,
        sovits_path,
        gpt_path,
        device,
        is_half
    )
    
    print(f"✓ GPT-SoVITS 模块导入成功")
    print(f"  - SoVITS 模型: {sovits_path}")
    print(f"  - GPT 模型: {gpt_path}")
    print(f"  - 推理设备: {device}")
    print(f"  - 半精度: {is_half}")
    print("=" * 60)
    
except ImportError as e:
    print(f"✗ 导入 GPT-SoVITS 模块失败: {e}")
    print("  请确保:")
    print("  1. 在 GPT-SoVITS 目录下运行此服务")
    print("  2. 已安装所有依赖: pip install -r requirements.txt")
    print("  3. 模型文件存在于 config.py 指定的路径")
    import traceback
    traceback.print_exc()
    sys.exit(1)
except Exception as e:
    print(f"✗ 初始化 GPT-SoVITS 模型失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# ==================== 配置 ====================
# 参考音频存储目录（存储在 digital-human-backend 便于统一管理）
REFERENCE_DIR = '/root/sj-tmp/digital-human-backend/uploads/references'
# 元数据文件路径
METADATA_FILE = os.path.join(REFERENCE_DIR, 'metadata.json')
# 允许的音频格式
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac', 'm4a'}
# 最大文件大小 (50MB)
MAX_FILE_SIZE = 50 * 1024 * 1024

# 创建必要的目录
os.makedirs(REFERENCE_DIR, exist_ok=True)

# ==================== 辅助函数 ====================

def load_metadata():
    """加载元数据"""
    if os.path.exists(METADATA_FILE):
        try:
            with open(METADATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载元数据失败: {e}")
            return {"voices": {}}
    return {"voices": {}}


def save_metadata(metadata):
    """保存元数据"""
    try:
        with open(METADATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存元数据失败: {e}")
        return False


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AUDIO_EXTENSIONS


def convert_audio_to_wav(input_path, output_path):
    """
    将音频文件转换为 WAV 格式（16kHz，单声道）
    GPT-SoVITS 内部会自动处理重采样，但统一格式便于管理
    """
    try:
        # 加载音频
        audio, sr = librosa.load(input_path, sr=None, mono=True)
        
        # 保存为 WAV 格式
        sf.write(output_path, audio, sr, subtype='PCM_16')
        
        # 获取音频时长
        duration = librosa.get_duration(y=audio, sr=sr)
        
        return True, duration, sr
    except Exception as e:
        return False, str(e), 0


# ==================== API 路由 ====================

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'service': 'GPT-SoVITS TTS Server',
        'version': '1.0.0'
    })


@app.route('/upload_reference', methods=['POST'])
def upload_reference():
    """
    上传参考音频
    
    请求参数:
        - audio_file: 音频文件 (multipart/form-data)
        - reference_text: 音频对应的文本
        - language: 语言 (可选, 默认'zh')
        - voice_name: 声音名称 (可选)
        - user_id: 用户ID (可选, 用于关联用户)
    
    返回:
        JSON: {
            "status": "success",
            "voice_id": "abc-123",
            "voice_name": "用户声音1",
            "reference_text": "你好世界",
            "audio_path": "references/abc-123.wav",
            "duration": 3.5,
            "sample_rate": 16000
        }
    """
    try:
        # 检查是否有文件
        if 'audio_file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': '请上传音频文件'
            }), 400
        
        audio_file = request.files['audio_file']
        reference_text = request.form.get('reference_text', '')
        language = request.form.get('language', 'zh')
        voice_name = request.form.get('voice_name', '默认声音')
        user_id = request.form.get('user_id', 'anonymous')
        
        # 验证文件
        if audio_file.filename == '':
            return jsonify({
                'status': 'error',
                'message': '文件名为空'
            }), 400
        
        if not allowed_file(audio_file.filename):
            return jsonify({
                'status': 'error',
                'message': f'不支持的音频格式，允许的格式: {", ".join(ALLOWED_AUDIO_EXTENSIONS)}'
            }), 400
        
        # 验证参考文本
        if not reference_text or len(reference_text.strip()) == 0:
            return jsonify({
                'status': 'error',
                'message': '参考文本不能为空'
            }), 400
        
        if len(reference_text) > 500:
            return jsonify({
                'status': 'error',
                'message': '参考文本过长（最多500字符）'
            }), 400
        
        # 生成唯一的 voice_id
        voice_id = str(uuid.uuid4())
        
        # 安全的文件名
        filename = secure_filename(audio_file.filename)
        file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'wav'
        
        # 临时保存上传的文件
        temp_path = os.path.join(REFERENCE_DIR, f'temp_{voice_id}.{file_ext}')
        audio_file.save(temp_path)
        
        # 检查文件大小
        if os.path.getsize(temp_path) > MAX_FILE_SIZE:
            os.remove(temp_path)
            return jsonify({
                'status': 'error',
                'message': f'文件过大（最大 {MAX_FILE_SIZE // (1024*1024)}MB）'
            }), 400
        
        # 转换为 WAV 格式
        output_path = os.path.join(REFERENCE_DIR, f'{voice_id}.wav')
        success, result, sample_rate = convert_audio_to_wav(temp_path, output_path)
        
        # 删除临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': f'音频处理失败: {result}'
            }), 500
        
        duration = result
        
        # 验证音频时长（建议 3-10 秒）
        if duration < 1:
            os.remove(output_path)
            return jsonify({
                'status': 'error',
                'message': '音频时长过短（至少需要 1 秒）'
            }), 400
        
        if duration > 30:
            os.remove(output_path)
            return jsonify({
                'status': 'error',
                'message': '音频时长过长（最多 30 秒）'
            }), 400
        
        # 加载元数据
        metadata = load_metadata()
        
        # 添加新的声音记录
        metadata['voices'][voice_id] = {
            'voice_name': voice_name,
            'audio_path': output_path,
            'reference_text': reference_text,
            'language': language,
            'user_id': user_id,
            'created_at': datetime.now().isoformat(),
            'duration': round(duration, 2),
            'sample_rate': int(sample_rate)
        }
        
        # 保存元数据
        if not save_metadata(metadata):
            return jsonify({
                'status': 'error',
                'message': '保存元数据失败'
            }), 500
        
        # 返回成功响应
        return jsonify({
            'status': 'success',
            'voice_id': voice_id,
            'voice_name': voice_name,
            'reference_text': reference_text,
            'audio_path': f'references/{voice_id}.wav',
            'duration': round(duration, 2),
            'sample_rate': int(sample_rate),
            'message': '参考音频上传成功'
        }), 201
        
    except Exception as e:
        print(f"上传参考音频时出错: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }), 500


@app.route('/synthesize', methods=['POST'])
def synthesize():
    """
    语音合成推理
    
    请求参数 (JSON):
        - text: 要合成的文本
        - voice_id: 参考声音ID
        - text_language: 文本语言 (可选, 默认'zh')
        - speed: 语速 (可选, 默认1.0)
        - top_k: 采样参数 (可选, 默认15)
        - top_p: 采样参数 (可选, 默认1.0)
        - temperature: 温度参数 (可选, 默认1.0)
    
    返回:
        音频文件流 (WAV格式)
    """
    try:
        # 解析请求数据
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': '请求数据为空'
            }), 400
        
        text = data.get('text', '')
        voice_id = data.get('voice_id', '')
        text_language = data.get('text_language', 'zh')
        speed = float(data.get('speed', 1.0))
        top_k = int(data.get('top_k', 15))
        top_p = float(data.get('top_p', 1.0))
        temperature = float(data.get('temperature', 1.0))
        
        # 验证参数
        if not text or len(text.strip()) == 0:
            return jsonify({
                'status': 'error',
                'message': '文本不能为空'
            }), 400
        
        if not voice_id:
            return jsonify({
                'status': 'error',
                'message': '请提供 voice_id'
            }), 400
        
        # 加载元数据
        metadata = load_metadata()
        
        # 查找参考音频
        if voice_id not in metadata['voices']:
            return jsonify({
                'status': 'error',
                'message': f'未找到 voice_id: {voice_id}'
            }), 404
        
        voice_info = metadata['voices'][voice_id]
        refer_wav_path = voice_info['audio_path']
        prompt_text = voice_info['reference_text']
        prompt_language = voice_info['language']
        
        # 检查参考音频文件是否存在
        if not os.path.exists(refer_wav_path):
            return jsonify({
                'status': 'error',
                'message': f'参考音频文件不存在: {refer_wav_path}'
            }), 404
        
        print(f"=" * 60)
        print(f"🎤 开始合成语音:")
        print(f"  📝 文本: {text}")
        print(f"  🎵 参考音频: {refer_wav_path}")
        print(f"  📄 参考文本: {prompt_text}")
        print(f"  🌍 文本语言: {text_language}")
        print(f"  ⚡ 参数: speed={speed}, top_k={top_k}, top_p={top_p}, temperature={temperature}")
        print(f"=" * 60)
        
        # 调用 GPT-SoVITS 进行语音合成
        try:
            print(f"🔄 正在调用 get_tts_wav...")
            # get_tts_wav 返回的是生成器
            audio_generator = get_tts_wav(
                ref_wav_path=refer_wav_path,
                prompt_text=prompt_text,
                prompt_language=prompt_language,
                text=text,
                text_language=text_language,
                top_k=top_k,
                top_p=top_p,
                temperature=temperature,
                speed=speed
            )
            print(f"✅ get_tts_wav 生成器创建完成")
            
            # 从生成器中获取音频数据
            audio_data = b''
            for audio_chunk in audio_generator:
                if isinstance(audio_chunk, bytes):
                    audio_data += audio_chunk
                else:
                    # 如果是其他类型，尝试转换
                    audio_data += bytes(audio_chunk)
            
            print(f"✅ 音频数据生成完成，原始大小: {len(audio_data)} bytes")
            
            # 解析 WAV 文件，去除末尾的零字节填充
            if len(audio_data) > 44:  # WAV header 至少 44 bytes
                # 找到 data chunk
                data_chunk_pos = audio_data.find(b'data')
                if data_chunk_pos > 0:
                    # data chunk 格式: 'data' + 4字节大小 + 音频数据
                    data_size_pos = data_chunk_pos + 4
                    data_start_pos = data_chunk_pos + 8
                    
                    # 从末尾查找最后一个非零字节
                    last_nonzero = len(audio_data) - 1
                    while last_nonzero > data_start_pos and audio_data[last_nonzero] == 0:
                        last_nonzero -= 1
                    
                    # 如果发现末尾有零字节填充，截断它
                    if last_nonzero < len(audio_data) - 1:
                        trimmed_size = last_nonzero + 1
                        zero_padding = len(audio_data) - trimmed_size
                        print(f"⚠️ 检测到末尾零字节填充: {zero_padding} bytes，正在去除...")
                        
                        import struct
                        
                        # 计算新的 data chunk 大小
                        new_data_size = trimmed_size - data_start_pos
                        
                        # 构建新的音频数据（不要先截断，避免索引错误）
                        # 1. RIFF header到data chunk大小字段之前的部分
                        # 2. 更新的data chunk大小
                        # 3. 截断后的audio data
                        audio_data = (
                            audio_data[:data_size_pos] +
                            struct.pack('<I', new_data_size) +
                            audio_data[data_start_pos:trimmed_size]
                        )
                        
                        # 更新 RIFF 文件总大小（整个文件大小 - 8）
                        new_file_size = len(audio_data) - 8
                        audio_data = (
                            audio_data[:4] +
                            struct.pack('<I', new_file_size) +
                            audio_data[8:]
                        )
                        
                        print(f"✅ 音频数据修剪完成，新大小: {len(audio_data)} bytes")
                        print(f"   data chunk 新大小: {new_data_size} bytes")
            
            # 创建 BytesIO 对象
            audio_buffer = BytesIO(audio_data)
            audio_buffer.seek(0)
            
        except Exception as tts_error:
            print(f"❌ 语音合成失败: {tts_error}")
            import traceback
            traceback.print_exc()
            raise
        
        # 检查返回结果
        if not audio_data or len(audio_data) == 0:
            return jsonify({
                'status': 'error',
                'message': '语音合成失败：生成的音频为空'
            }), 500
        
        print(f"✓ 语音合成成功，准备返回音频文件")
        
        # 返回音频文件流
        return send_file(
            audio_buffer,
            mimetype='audio/wav',
            as_attachment=False,
            download_name='synthesized.wav'
        )
        
    except Exception as e:
        print(f"语音合成时出错: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }), 500


@app.route('/list_voices', methods=['GET'])
def list_voices():
    """
    列出所有已注册的声音
    
    查询参数:
        - user_id: 用户ID (可选, 用于筛选特定用户的声音)
    
    返回:
        JSON: {
            "status": "success",
            "voices": [...]
        }
    """
    try:
        user_id = request.args.get('user_id', None)
        
        # 加载元数据
        metadata = load_metadata()
        
        # 筛选声音列表
        voices = []
        for voice_id, voice_info in metadata['voices'].items():
            # 如果指定了 user_id，只返回该用户的声音
            if user_id and voice_info.get('user_id') != user_id:
                continue
            
            voices.append({
                'voice_id': voice_id,
                'voice_name': voice_info['voice_name'],
                'reference_text': voice_info['reference_text'],
                'duration': voice_info['duration'],
                'created_at': voice_info['created_at'],
                'user_id': voice_info.get('user_id', 'anonymous')
            })
        
        # 按创建时间倒序排序
        voices.sort(key=lambda x: x['created_at'], reverse=True)
        
        return jsonify({
            'status': 'success',
            'count': len(voices),
            'voices': voices
        })
        
    except Exception as e:
        print(f"列出声音列表时出错: {e}")
        return jsonify({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }), 500


@app.route('/delete_voice/<voice_id>', methods=['DELETE'])
def delete_voice(voice_id):
    """
    删除参考声音
    
    路径参数:
        - voice_id: 声音ID
    
    返回:
        JSON: {"status": "success"}
    """
    try:
        # 加载元数据
        metadata = load_metadata()
        
        # 检查声音是否存在
        if voice_id not in metadata['voices']:
            return jsonify({
                'status': 'error',
                'message': f'未找到 voice_id: {voice_id}'
            }), 404
        
        voice_info = metadata['voices'][voice_id]
        audio_path = voice_info['audio_path']
        
        # 删除音频文件
        if os.path.exists(audio_path):
            os.remove(audio_path)
            print(f"✓ 已删除音频文件: {audio_path}")
        
        # 从元数据中删除
        del metadata['voices'][voice_id]
        
        # 保存元数据
        if not save_metadata(metadata):
            return jsonify({
                'status': 'error',
                'message': '保存元数据失败'
            }), 500
        
        return jsonify({
            'status': 'success',
            'message': f'声音 {voice_id} 已删除'
        })
        
    except Exception as e:
        print(f"删除声音时出错: {e}")
        return jsonify({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }), 500


# ==================== 主程序 ====================

if __name__ == '__main__':
    print("=" * 60)
    print("  GPT-SoVITS TTS Flask 服务")
    print("=" * 60)
    print(f"  参考音频存储目录: {REFERENCE_DIR}")
    print(f"  元数据文件: {METADATA_FILE}")
    print("=" * 60)
    print()
    print("启动服务...")
    print()
    print("API 端点:")
    print("  POST   /upload_reference  - 上传参考音频")
    print("  POST   /synthesize        - 语音合成")
    print("  GET    /list_voices       - 列出所有声音")
    print("  DELETE /delete_voice/:id  - 删除声音")
    print("  GET    /health            - 健康检查")
    print("=" * 60)
    
    # 启动服务
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=True,
        threaded=True
    )

