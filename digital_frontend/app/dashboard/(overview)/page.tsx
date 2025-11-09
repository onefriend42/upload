"use client";

import { MdIcon } from "react-material-web";
import styles from "./overview.module.css";
import Link from 'next/link';
import VRMCanvas from "@/app/ui/widget/chat/VRMCanvas";
import CanvasPanel from "@/app/ui/widget/chat/CanvasPanel";

const ChatHistory = () => {
  return (
    <div className={styles.chatHistoryContainer}>
      <div className={styles.characterBoxTitle}>数字人聊天</div>
      <div className={styles.chatHistory}>
        <div className={`${styles.messageItem} ${styles.left}`}>

          <div className={styles.messageContent}>
            你好！我是你的AI助教助手，有什么我可以帮你的吗？
          </div>
        </div>
        <div className={`${styles.messageItem} ${styles.right}`}>
          
          <div className={styles.messageContent}>
            我想了解更多关于数字人的信息。
          </div>
        </div>
        <div className={`${styles.messageItem} ${styles.left}`}>
          <div className={styles.messageContent}>
            我是基于AI技术的虚拟助教,可以帮助你完成各种任务比如回答问题、提供建议等。你可以根据自己的需求创建专属的数字人。
          </div>
        </div>
        <div className={`${styles.messageItem} ${styles.right}`}>
          
          <div className={styles.messageContent}>
            我怎样可以创建一个数字人？
          </div>
        </div>
        <div className={`${styles.messageItem} ${styles.left}`}>
          
          <div className={styles.messageContent}>
            点击左侧数字人模块下方的按钮即可创建数字人啦。
          </div>
        </div>
      </div>
      <div className={styles.chatButtonWrapper}>
        <Link href="/dashboard/data/chat-prepare" className={styles.chatButton}>
          点击进入聊天
          <MdIcon className={styles.chatIcon}>chat</MdIcon>
        </Link>
      </div>
    </div>
  );
};

const CharacterBox = () => {
  return (
    <div className={styles.characterBox}>
      <div className={styles.characterBoxTitle}>数字人</div>
      <div className={styles.modelPreview}>
        <VRMCanvas debug={false} />
      </div>
      <div className={styles.chatButtonWrapper}>
        <Link href="/dashboard/data/custom/custom-character" className={styles.chatButton}>
          点击自定义数字人
          <MdIcon className={styles.chatIcon}>person_add</MdIcon>
        </Link>
      </div>
    </div>
  );
};

export default function Page() {
  return (
    <div className={styles.container}>
      <div className={styles.mainContent}>
        <header className={styles.header}>
          <h1>数字人中心，你的AI助教</h1>
        </header>

        <div className={styles.content}>
          <div className={styles.mainSection}>
            <CharacterBox />
          </div>

          <ChatHistory />
        </div>
      </div>
    </div>
  );
}
