import { useState, useEffect } from 'react';
import { chatWithVoice } from '@/app/lib/client/actions/data-fetch';
import AudioPlayer from './AudioPlayer';
import styles from './ChatBox.module.css';

interface ChatBoxProps {
  userId: string;
  modelId: string;
  voiceConfig: {
    refer_wav_path: string;
    refer_text: string;
    refer_language: string;
  };
}

export default function ChatBox({ userId, modelId, voiceConfig }: ChatBoxProps) {
  const [message, setMessage] = useState('');
  const [responses, setResponses] = useState<Array<{
    text: string;
    audio: string;
    timestamp: number;
  }>>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || isLoading) return;

    setIsLoading(true);
    try {
      const response = await chatWithVoice(
        userId,
        modelId,
        message,
        voiceConfig
      );

      setResponses(prev => [...prev, {
        text: response.text,
        audio: response.audio,
        timestamp: Date.now()
      }]);
      setMessage('');
    } catch (error) {
      console.error('Error sending message:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles['chat-container']}>
      <div className={styles.messages}>
        {responses.map((response, index) => (
          <div key={response.timestamp} className={styles.message}>
            <p>{response.text}</p>
            <AudioPlayer audioData={response.audio} />
          </div>
        ))}
      </div>
      
      <form onSubmit={handleSubmit} className={styles['input-form']}>
        <input
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="输入消息..."
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading}>
          {isLoading ? '发送中...' : '发送'}
        </button>
      </form>
    </div>
  );
} 