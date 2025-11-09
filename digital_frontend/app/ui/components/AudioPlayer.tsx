import { useEffect, useRef, useState } from 'react';

interface AudioPlayerProps {
  audioData: string; // base64 encoded audio data
  autoPlay?: boolean;
}

export default function AudioPlayer({ audioData, autoPlay = true }: AudioPlayerProps) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    if (audioData && audioRef.current) {
      console.log('🔊 AudioPlayer: 接收到音频数据');
      console.log('   数据长度:', audioData.length, 'bytes');
      console.log('   前50字符:', audioData.substring(0, 50));
      console.log('   后50字符:', audioData.substring(audioData.length - 50));
      console.log('   autoPlay:', autoPlay);
      
      setLoadError(null);
      
      // 先停止当前播放
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
      
      const audioSrc = `data:audio/wav;base64,${audioData}`;
      audioRef.current.src = audioSrc;
      
      // 监听加载事件
      const handleLoadedMetadata = () => {
        console.log('✅ 音频元数据加载成功');
        console.log('   时长:', audioRef.current?.duration, '秒');
      };
      
      const handleCanPlay = () => {
        console.log('✅ 音频可以播放');
        if (autoPlay && audioRef.current) {
          console.log('🎵 尝试自动播放音频...');
          audioRef.current.play()
            .then(() => {
              console.log('✅ 音频播放成功');
            })
            .catch(error => {
              console.error('❌ 音频播放失败:', error);
              console.error('   可能原因: 浏览器阻止自动播放，需要用户交互');
              setLoadError('浏览器阻止自动播放，请手动点击播放按钮');
            });
        }
      };
      
      const handleError = (e: Event) => {
        const audio = e.target as HTMLAudioElement;
        console.error('❌ 音频加载失败:');
        console.error('   错误代码:', audio.error?.code);
        console.error('   错误信息:', audio.error?.message);
        
        let errorMsg = '音频加载失败';
        if (audio.error) {
          switch (audio.error.code) {
            case 1:
              errorMsg = '音频加载被中止';
              break;
            case 2:
              errorMsg = '网络错误';
              break;
            case 3:
              errorMsg = '音频解码失败';
              break;
            case 4:
              errorMsg = '不支持的音频格式';
              break;
          }
        }
        setLoadError(errorMsg);
      };
      
      audioRef.current.addEventListener('loadedmetadata', handleLoadedMetadata);
      audioRef.current.addEventListener('canplay', handleCanPlay);
      audioRef.current.addEventListener('error', handleError);
      
      // 手动触发加载
      audioRef.current.load();
      
      return () => {
        if (audioRef.current) {
          audioRef.current.removeEventListener('loadedmetadata', handleLoadedMetadata);
          audioRef.current.removeEventListener('canplay', handleCanPlay);
          audioRef.current.removeEventListener('error', handleError);
        }
      };
    } else {
      if (!audioData) console.warn('⚠️ AudioPlayer: 没有音频数据');
      if (!audioRef.current) console.warn('⚠️ AudioPlayer: audio ref 未初始化');
    }
  }, [audioData, autoPlay]);

  return (
    <div style={{ display: 'none' }}>
      <audio ref={audioRef} />
      {loadError && (
        <div style={{ color: 'red', fontSize: '12px', marginTop: '5px' }}>
          {loadError}
        </div>
      )}
    </div>
  );
} 