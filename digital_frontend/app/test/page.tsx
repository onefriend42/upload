'use client';

import ChatBox from '../ui/components/ChatBox';
import FileUpload from '../ui/widget/data/custom-character/FileUpload';
import styles from './page.module.css';
import { useState } from 'react';

export default function TestPage() {
  const [voiceConfig, setVoiceConfig] = useState({
    refer_wav_path: "",
    refer_text: "",
    refer_language: "中文"
  });

  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [isConfigValid, setIsConfigValid] = useState(false);
  const [showChat, setShowChat] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string>("");

  // 处理音频文件上传
  const handleFileUpload = async (file: File) => {
    setAudioFile(file);
    setUploadStatus("上传中...");

    try {
      // 创建 FormData 对象
      const formData = new FormData();
      formData.append('file', file);

      // 发送文件到服务器
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('上传失败');
      }

      const data = await response.json();
      
      if (data.error) {
        throw new Error(data.error);
      }
      
      // 更新配置中的文件路径
      setVoiceConfig(prev => ({
        ...prev,
        refer_wav_path: data.filePath // 使用服务器返回的绝对路径
      }));
      
      setUploadStatus("上传成功");
      validateConfig();
    } catch (error) {
      console.error('上传错误:', error);
      setUploadStatus("上传失败，请重试");
      // 清除之前的文件路径
      setVoiceConfig(prev => ({
        ...prev,
        refer_wav_path: ""
      }));
    }
  };

  // 处理文本输入
  const handleTextChange = (event: React.ChangeEvent<HTMLTextAreaElement>) => {
    setVoiceConfig(prev => ({
      ...prev,
      refer_text: event.target.value
    }));
    validateConfig();
  };

  // 处理语言选择
  const handleLanguageChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setVoiceConfig(prev => ({
      ...prev,
      refer_language: event.target.value
    }));
    validateConfig();
  };

  // 验证配置是否完整
  const validateConfig = () => {
    const isValid = !!(audioFile && voiceConfig.refer_text && voiceConfig.refer_language && voiceConfig.refer_wav_path);
    setIsConfigValid(isValid);
  };

  // 开始聊天
  const handleStartChat = () => {
    setShowChat(true);
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1>语音聊天测试</h1>
      </div>

      <div className={styles.configSection}>
        <div className={styles.uploadSection}>
          <h3>上传参考音频</h3>
          <FileUpload type="audio" passFile={handleFileUpload} />
          {uploadStatus && (
            <p className={uploadStatus.includes('成功') ? styles.success : styles.warning}>
              {uploadStatus}
            </p>
          )}
          {voiceConfig.refer_wav_path && (
            <p className={styles.info}>
              文件路径: {voiceConfig.refer_wav_path}
            </p>
          )}
        </div>

        <div className={styles.inputSection}>
          <div className={styles.textField}>
            <h3>参考音频文本</h3>
            <textarea
              rows={3}
              className={styles.textarea}
              value={voiceConfig.refer_text}
              onChange={handleTextChange}
              placeholder="请输入参考音频对应的文本内容"
            />
          </div>

          <div className={styles.textField}>
            <h3>语言类型</h3>
            <input
              type="text"
              className={styles.input}
              value={voiceConfig.refer_language}
              onChange={handleLanguageChange}
              placeholder="请输入语言类型"
            />
          </div>
        </div>

        <div className={styles.configStatus}>
          <h3>当前配置状态：</h3>
          <pre>{JSON.stringify(voiceConfig, null, 2)}</pre>
          {!isConfigValid ? (
            <p className={styles.warning}>请完成所有配置后开始聊天</p>
          ) : !showChat && (
            <div className={styles.startChatSection}>
              <p className={styles.success}>配置已完成！</p>
              <button 
                className={styles.startButton}
                onClick={handleStartChat}
              >
                开始聊天测试
              </button>
            </div>
          )}
        </div>
      </div>
      
      <div className={styles.chatSection}>
        {showChat ? (
          <ChatBox 
            userId="test-user"
            modelId="test-model"
            voiceConfig={voiceConfig}
          />
        ) : (
          <div className={styles.placeholder}>
            {isConfigValid 
              ? '点击上方的"开始聊天测试"按钮开始测试'
              : '请完成上方的语音配置后开始聊天'
            }
          </div>
        )}
      </div>
    </div>
  );
} 