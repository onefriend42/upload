"use client";

import { useState } from "react";
import styles from "./SoundControlButton.module.css"; // 导入相应的样式模块
//import { MdVolumeOff, MdVolumeUp } from "react-icons/md"; // 使用 react-icons 提供的音量图标

export default function SoundControlButton() {
  const [isMuted, setIsMuted] = useState(false);

  // 声音控制处理函数
  const handleToggleMute = () => {
    setIsMuted((prev) => !prev);

    const videoElements = document.getElementsByTagName("video");
    const audioElements = document.getElementsByTagName("audio");

    // 静音/取消静音所有视频和音频元素
    for (let i = 0; i < videoElements.length; i++) {
      videoElements[i].muted = !isMuted;
    }
    for (let i = 0; i < audioElements.length; i++) {
      audioElements[i].muted = !isMuted;
    }
  };

  return (
    <button className={styles.soundControlButton} onClick={handleToggleMute}>
      {/*{isMuted ? (
        <MdVolumeOff className={styles.icon} />
      ) : (
        <MdVolumeUp className={styles.icon} />
      )}*/}
    </button>
  );
}
