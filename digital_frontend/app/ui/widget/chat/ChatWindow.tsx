"use client";

import "./ChatWindow.css";
import styles from "./ChatWindow.module.css";
import PromptInput from "./PromptInput";
import { useState, useEffect } from "react";
import clsx from "clsx";
import { chatStreamed, chat, ask, getEmotion, chatWithAudioStream } from "@/app/lib/client/actions/data-fetch";
import Markdown from "marked-react";
import { MdLinearProgress } from "react-material-web";
import { useExpressionState, useVoiceConfigState,useVRMAnimaterState } from "@/app/lib/client/states/states";

import { convertExpression } from "@/app/lib/client/services/features/lib/utils";
import { useChatModeState } from "@/app/lib/client/states/states";
import AudioPlayer from "@/app/ui/components/AudioPlayer";
import { AudioLipSync } from "@/app/lib/client/services/features/AudioLipSync";
import { useRef } from "react";

// 转换表情参数格式：_vrm 后缀 -> 无后缀（组件外部定义，避免重复创建）
const convertEmotionData = (emotionData: any) => {
  if (!emotionData) return null;
  return {
    angry: emotionData.angry_vrm || 0,
    happy: emotionData.happy_vrm || 0,
    neutral: emotionData.Neutral_vrm || 0,
    relaxed: emotionData.relaxed_vrm || 0,
    sad: emotionData.sad_vrm || 0,
    surprised: emotionData.Surprised_vrm || 0
  };
};

export default function ChatWindow({
  activeAvatarId,
}: {
  activeAvatarId: string;
}) {
  const [chatHistory, setChatHistory] = useState<
    { text: string; emotions: any[]; audio?: string }[]
  >([]);
  const [currentResponse, setCurrentResponse] = useState<string>("");
  const [generating, setGenerating] = useState<boolean>(false);
  const [voiceId, setVoiceId] = useState<string | null>(null);
  const [audioQueue, setAudioQueue] = useState<string[]>([]);
  const [emotionQueue, setEmotionQueue] = useState<any[]>([]);
  const [isPlayingAudio, setIsPlayingAudio] = useState<boolean>(false);
  
  // 嘴巴同步控制器
  const audioLipSyncRef = useRef<AudioLipSync | null>(null);
  const currentAudioRef = useRef<HTMLAudioElement | null>(null);
  
  const [animater] = useVRMAnimaterState((state) => [state.move_animater]);
  const [setExpressionScores] = useExpressionState((state) => [
    state.setExpressionScores,
  ]);
  const [chatMode] = useChatModeState((state) => [
    state.chatMode,
  ]);
  
  // 使用全局语音配置
  const [voiceConfig] = useVoiceConfigState((state) => [
    state.voiceConfig
  ]);
  
  // 获取当前角色的 voice_id
  useEffect(() => {
    async function fetchVoiceId() {
      try {
        console.log("🔍 Fetching voice_id for avatar:", activeAvatarId);
        // 从数据库获取角色的 voice_id
        const response = await fetch(`/api/avatar/${activeAvatarId}`);
        console.log("📡 API response status:", response.status);
        
        if (response.ok) {
          const data = await response.json();
          console.log("✅ Avatar data:", data);
          console.log("🎤 Voice ID from API:", data.voice_id);
          
          // 设置 voiceId，即使为 null 也要设置
          setVoiceId(data.voice_id || null);
          console.log("🎤 Voice ID loaded:", data.voice_id || "NULL (no voice configured)");
          
          // 如果 voice_id 为 null，给出提示
          if (!data.voice_id) {
            console.warn("⚠️ 该角色没有配置语音（voice_id 为 NULL），将使用文本模式。如需启用语音，请为角色上传参考音频。");
          }
        } else {
          const errorText = await response.text();
          console.warn("⚠️ Failed to fetch avatar, status:", response.status, "error:", errorText);
          setVoiceId(null);
        }
      } catch (error) {
        console.error("❌ Failed to fetch voice_id:", error);
        setVoiceId(null);
      }
    }
    
    if (activeAvatarId) {
      fetchVoiceId();
    } else {
      console.warn("⚠️ activeAvatarId is empty, cannot fetch voice_id");
      setVoiceId(null);
    }
  }, [activeAvatarId]);

  // 音频队列播放管理（同时应用表情）
  useEffect(() => {
    // 如果没有音频或正在播放，不做任何事
    if (audioQueue.length === 0 || isPlayingAudio) {
      return;
    }
    
    const playNextAudio = async () => {
      const audioData = audioQueue[0];
      const emotionData = emotionQueue[0]; // 对应的表情数据
      
      console.log(`🎵 开始播放队列中的音频 (队列剩余: ${audioQueue.length})`);
      console.log(`😊 当前表情队列:`, emotionQueue);
      console.log(`😊 当前要应用的表情数据:`, emotionData);
      
      setIsPlayingAudio(true);
      
      // 应用表情（如果有）
      if (emotionData && typeof emotionData === 'object') {
        console.log('✨ 原始表情参数:', emotionData);
        const convertedEmotion = convertEmotionData(emotionData);
        if (convertedEmotion) {
          console.log('✨ 转换后的表情参数:', convertedEmotion);
          setExpressionScores(convertedEmotion);
        }
      } else {
        console.warn('⚠️ 表情数据无效或不存在，跳过表情应用:', emotionData);
      }
      
      try {
        // 创建一个隐藏的 audio 元素
        const audio = new Audio(`data:audio/wav;base64,${audioData}`);
        currentAudioRef.current = audio;
        
        // 播放结束后，从队列中移除并标记为未播放状态
        audio.onended = () => {
          console.log('✅ 音频播放完成');
          
          // 停止嘴巴同步
          if (audioLipSyncRef.current) {
            audioLipSyncRef.current.stop();
            audioLipSyncRef.current = null;
          }
          currentAudioRef.current = null;
          
          // 移除当前的音频和表情
          setIsPlayingAudio(false);
          setAudioQueue((prev) => prev.slice(1));
          setEmotionQueue((prev) => prev.slice(1));
          
          // 只有当队列为空时，才将表情渐变回中性
          // 如果队列中还有内容，下一次循环会自动应用新表情
          if (audioQueue.length <= 1) { // 因为还没更新 state，所以检查是否 <= 1
            console.log('😐 所有音频播放完成，表情渐变回中性');
            setExpressionScores({
              neutral: 1.0,
              happy: 0,
              sad: 0,
              angry: 0,
              relaxed: 0,
              surprised: 0
            });
          } else {
            console.log('🎵 队列中还有音频，保持当前表情直到下一句');
          }
        };
        
        audio.onerror = (error) => {
          console.error('❌ 音频播放失败:', error);
          
          // 停止嘴巴同步
          if (audioLipSyncRef.current) {
            audioLipSyncRef.current.stop();
            audioLipSyncRef.current = null;
          }
          currentAudioRef.current = null;
          
          // 即使失败也移除，避免卡住
          setIsPlayingAudio(false);
          setAudioQueue((prev) => prev.slice(1));
          setEmotionQueue((prev) => prev.slice(1));
        };
        
        // 音频开始播放时，启动嘴巴同步
        const startLipSync = () => {
          // 检查是否有VRM模型和animater
          if (animater && animater.vrm && animater.vrm.expressionManager) {
            // 停止之前的嘴巴同步（如果有）
            if (audioLipSyncRef.current) {
              audioLipSyncRef.current.stop();
            }
            
            // 创建新的嘴巴同步控制器
            audioLipSyncRef.current = new AudioLipSync();
            
            // 启动嘴巴同步
            try {
              audioLipSyncRef.current.start(audio, animater.vrm);
              console.log('🎤 嘴巴同步已启动');
            } catch (error) {
              console.error('❌ 启动嘴巴同步失败:', error);
              audioLipSyncRef.current = null;
            }
          } else {
            console.warn('⚠️ VRM模型不可用，跳过嘴巴同步');
          }
        };
        
        // 在音频可以播放时准备，在播放时启动
        audio.oncanplay = () => {
          console.log('🎵 音频已准备好');
        };
        
        // 开始播放音频
        await audio.play();
        console.log('▶️ 音频开始播放');
        
        // 播放后立即启动嘴巴同步
        startLipSync();
      } catch (error) {
        console.error('❌ 无法播放音频:', error);
        setIsPlayingAudio(false);
        setAudioQueue((prev) => prev.slice(1));
        setEmotionQueue((prev) => prev.slice(1));
      }
    };
    
    playNextAudio();
  }, [audioQueue, isPlayingAudio, emotionQueue, setExpressionScores, animater]);
  
  // 组件卸载时清理嘴巴同步
  useEffect(() => {
    return () => {
      if (audioLipSyncRef.current) {
        audioLipSyncRef.current.stop();
        audioLipSyncRef.current = null;
      }
    };
  }, []);
  const triggerAction = async (message: string) => {
    if (!animater) {
      console.warn("动画器不可用");
      return;
    }
    
    try {
      if (animater.canPlayAction() || true) {
        await animater.triggerActionByText(message);
      }
    } catch (error) {
      console.error("触发动作失败:", error);
    }
  };
  
  const handlePromptStreamed = async (prompt: string) => {
    setChatHistory((prev) => [...prev, { text: prompt, emotions: [] }]);
    setCurrentResponse("");

    let completeResponse = "";

    try {
      const stream = await chatStreamed(prompt);
      const reader = stream.getReader();

      let done = false;

      while (!done) {
        const { value, done: readerDone } = await reader.read();
        console.log(value);
        done = readerDone;

        if (value) {
          setCurrentResponse((prev) => prev + value.response);
          completeResponse += value.response;
        }
      }

      // Append the completed response to chat history
      setChatHistory((prev) => [
        ...prev,
        { text: completeResponse, emotions: [] },
      ]);
      setCurrentResponse("");
    } catch (error) {
      console.error("Error getting response:", error);
    }
  };

  // 处理流式聊天 + 流式语音（按句子播放）
  const handleChatWithAudio = async (message: string): Promise<void> => {
    if (!voiceId) {
      console.warn("Voice ID not available, falling back to text-only mode");
      return handleChat(message);
    }
    
    setChatHistory((prev) => [...prev, { text: message, emotions: [] }]);
    setGenerating(true);
    setCurrentResponse("");
    
    // 清空音频和表情队列，避免上一轮对话的数据残留
    setAudioQueue([]);
    setEmotionQueue([]);
    setIsPlayingAudio(false);
    
    let completeResponse = "";
    
    try {
      const stream = await chatWithAudioStream(
        "e19bfdfc-3cf7-4cfa-ba18-9037fdd4bf33",
        activeAvatarId,
        message,
        voiceId
      );
      
      const reader = stream.getReader();
      let done = false;
      
      while (!done) {
        const { value, done: readerDone } = await reader.read();
        done = readerDone;
        
        if (value) {
          const chunk = value;
          
          if (chunk.type === 'text') {
            // 文本块：立即显示
            setCurrentResponse((prev) => prev + chunk.data);
            completeResponse += chunk.data;
          } else if (chunk.type === 'audio') {
            // 音频块：每个都是完整的 WAV 文件（一个句子）
            console.log(`🎵 收到句子音频: ${chunk.sentence || '(无句子信息)'}, 大小: ${chunk.data.length} bytes`);
            console.log(`   当前音频队列长度: ${audioQueue.length}`);
            
            // 立即添加到音频队列播放
            setAudioQueue((prev) => {
              console.log(`   ➕ 添加音频到队列，新长度: ${prev.length + 1}`);
              return [...prev, chunk.data];
            });
          } else if (chunk.type === 'emotion') {
            // 表情块：VRM 表情参数
            console.log(`😊 收到句子表情: ${chunk.sentence || '(无句子信息)'}`);
            console.log(`   原始表情参数:`, chunk.data);
            console.log(`   参数类型:`, typeof chunk.data);
            console.log(`   参数键:`, chunk.data ? Object.keys(chunk.data) : '无');
            console.log(`   当前表情队列长度: ${emotionQueue.length}`);
            
            // 添加到表情队列
            if (chunk.data && typeof chunk.data === 'object') {
              setEmotionQueue((prev) => {
                const newQueue = [...prev, chunk.data];
                console.log(`   ➕ 添加表情到队列，新长度: ${newQueue.length}`);
                console.log(`   新队列内容:`, newQueue);
                return newQueue;
              });
            } else {
              console.error('❌ 表情数据格式无效:', chunk.data);
            }
          } else if (chunk.type === 'complete') {
            // 完成标记
            console.log("Stream complete");
          } else if (chunk.type === 'error') {
            throw new Error(chunk.message);
          }
        }
      }
      
      console.log('✅ 流式接收完成');
      
      // 注意：表情已经在流式过程中逐句应用，不需要再次获取整体表情
      // 否则会覆盖正在播放的流式表情队列
      
      // 添加到聊天历史（不包含音频和表情，因为已经在队列中流式播放）
      setChatHistory((prev) => [
        ...prev,
        { 
          text: completeResponse, 
          emotions: [] // 表情已在流式过程中应用，这里不再存储
        },
      ]);
      setCurrentResponse("");
      
    } catch (error) {
      console.error("流式聊天+语音错误:", error);
      setChatHistory((prev) => [
        ...prev,
        { 
          text: typeof error === 'object' && error !== null && 'message' in error
            ? `抱歉，${(error as Error).message}` 
            : "抱歉，发生了错误，请稍后重试",
          emotions: [] 
        },
      ]);
    } finally {
      await triggerAction(message);
      setGenerating(false);
    }
  };

  const handleChat = async (message: string): Promise<void> => {
    console.log("📝 handleChat called");
    console.log("🎤 Current voiceId:", voiceId);
    console.log("💬 Current chatMode:", chatMode);
    
    // 如果有 voiceId，使用流式聊天+语音
    if (voiceId && chatMode === "chat") {
      console.log("✅ Using audio stream mode");
      return handleChatWithAudio(message);
    }
    
    console.log("📄 Using text-only mode");
    // 否则使用普通文本模式
    setChatHistory((prev) => [...prev, { text: message, emotions: [] }]);
    setGenerating(true);
    
    try {
      if (chatMode === "chat") {
        // 使用无语音的流式输出
        setCurrentResponse("");
        let completeResponse = "";

        try {
          const stream = await chatStreamed(message);
          const reader = stream.getReader();

          let done = false;

          while (!done) {
            const { value, done: readerDone } = await reader.read();
            console.log(value);
            done = readerDone;

            if (value) {
              setCurrentResponse((prev) => prev + value.response);
              completeResponse += value.response;
            }
          }

          // 获取表情数据
          let emotionData: any[] = [];
          try {
            console.log("completeResponse", completeResponse);
            const expressionStore = await getEmotion(completeResponse);
            emotionData = [expressionStore];
            console.log("emotionData", emotionData);
            // 设置表情状态
            setExpressionScores(expressionStore);
            console.log("expressionStore", expressionStore);
          } catch (emotionError) {
            console.error("获取表情失败:", emotionError);
            // 如果表情获取失败，使用默认表情
            emotionData = [];
          }

          // 将完成的响应添加到聊天历史
          setChatHistory((prev) => [
            ...prev,
            { 
              text: completeResponse, 
              emotions: emotionData,
              // 不包含 audio 字段，因为是无语音模式
            },
          ]);
          setCurrentResponse("");
        } catch (streamError) {
          console.error("流式输出错误:", streamError);
          throw streamError;
        }
        
      } else if (chatMode === "query") {
        // 使用无语音的查询模式
        const response = await ask(
          "e19bfdfc-3cf7-4cfa-ba18-9037fdd4bf33",
          activeAvatarId,
          message
        );
        
        console.log('查询响应:', response);
        
        // 获取表情数据
        let emotionData: any[] = [];
        try {
          const expressionStore = await getEmotion(response.result);
          emotionData = [expressionStore];
          // 设置表情状态
          setExpressionScores(expressionStore);
        } catch (emotionError) {
          console.error("获取表情失败:", emotionError);
          // 如果表情获取失败，使用默认表情
          emotionData = [];
        }
        
        setChatHistory((prev) => [
          ...prev,
          { 
            text: response.result, 
            emotions: emotionData,
            // 不包含 audio 字段，因为是无语音模式
          },
        ]);
      }
    } catch (error: any) {
      console.error("聊天错误:", error);
      setChatHistory((prev) => [
        ...prev,
        { 
          text: typeof error.message === 'string' 
            ? `抱歉，${error.message}` 
            : "抱歉，发生了错误，请稍后重试",
          emotions: [] 
        },
      ]);
    }
    // ✏️ 新增：在发送消息前触发动作
    await triggerAction(message);
    setGenerating(false);
  };

  return (
    <>
      <div className={styles["chat-history"]}>
        {chatHistory.map((entry, index) => (
          <div
            key={index}
            className={clsx(
              "chat-entry",
              index % 2 !== 0 ? "chat-entry-character" : "chat-entry-user"
            )}
          >
            <div
              className={clsx(
                styles["chat-entry-text"],
                index % 2 !== 0
                  ? styles["chat-entry-text-character"]
                  : styles["chat-entry-text-user"]
              )}
            >
              <Markdown>{entry.text}</Markdown>
              {entry.audio && <AudioPlayer audioData={entry.audio} autoPlay={true} />}
            </div>
          </div>
        ))}
        {generating && (
          <div className={styles.generating}>
            <p>角色正在思考...</p>
            <MdLinearProgress indeterminate max={1}></MdLinearProgress>
          </div>
        )}
        {currentResponse && (
          <div className="chat-entry chat-entry-character">
            <div
              className={clsx(
                styles["chat-entry-text"],
                styles["chat-entry-text-character"]
              )}
            >
              <p>{currentResponse}</p>
            </div>
          </div>
        )}
      </div>
      <div className={styles["chat-input"]}>
        <PromptInput onSubmit={handleChat} />
      </div>
    </>
  );
}