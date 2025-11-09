"use client";

import { useState } from "react";
import { MdElevatedCard, MdIcon } from "react-material-web";
import styles from "@/app/dashboard/data/chat-prepare/chat-prepare.module.css";

interface ChatObject {
  object: string;
  description: string;
}

interface Plugin {
  name: string;
  description: string;
}

interface ChatConfigProps {
  chat_objects: ChatObject[];
  plugin_list: Plugin[];
}

export default function ChatConfig({ chat_objects, plugin_list }: ChatConfigProps) {
  const [selectedChat, setSelectedChat] = useState<string | null>(null);
  const [selectedPlugin, setSelectedPlugin] = useState<string | null>(null);

  return (
    <>
      <div className={styles["chat-group"]}>
        <div className={styles["selectors-header"]}>
          <h3>选择聊天模式</h3>
        </div>
        <div className={styles["chat-group-content"]}>
          {chat_objects.map((object) => (
            <MdElevatedCard
              className={styles["group-card"]}
              key={object.description + object.object}
              onClick={() => setSelectedChat(object.object)}
            >
              <h3>{object.object}</h3>
              <p>{object.description}</p>
              {selectedChat === object.object && (
                <div className={styles.checkmark}>
                  <MdIcon>check_circle</MdIcon>
                </div>
              )}
            </MdElevatedCard>
          ))}
        </div>
      </div>
      {/* 管理角色 */}
      <div className={styles["plugin-selector"]}>
        <div className={styles["selectors-header"]}>
          <h3>选择插件</h3>
        </div>
        <div className={styles["plugin-selector-content"]}>
          {plugin_list.map((plugin) => (
            <MdElevatedCard
              className={styles["group-card"]}
              key={plugin.description + plugin.name}
              onClick={() => setSelectedPlugin(plugin.name)}
            >
              <div className={styles["selector-content-in"]}>
                <div className={styles["selector-content-in-left"]}>
                  <h3>{plugin.name}</h3>
                  <div className={styles.line}></div>
                  <p>{plugin.description}</p>
                </div>
                <div className={styles["selector-content-in-right"]}>
                  <div className={`${styles["selector-content-in-right-image"]} ${
                    plugin.name === "绘画插件" ? styles["drawing-plugin-image"] : 
                    plugin.name === "音乐插件" ? styles["music-plugin-image"] : ""
                  }`}>
                  </div>
                </div>
              </div>
              {selectedPlugin === plugin.name && (
                <div className={styles.checkmark}>
                  <MdIcon>check_circle</MdIcon>
                </div>
              )}
            </MdElevatedCard>
          ))}
        </div>
      </div>
    </>
  );
} 