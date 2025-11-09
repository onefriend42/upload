"use client";

import { ChatMode } from "@/app/lib/client/types/states-deginitions";
import { useChatModeState } from "@/app/lib/client/states/states";
import {
  MdOutlinedSegmentedButtonSet,
  MdOutlinedSegmentedButton,
} from "react-material-web";
import styles from "./ChatModeSwitcher.module.css";
import { useCallback } from "react";

export default function ChatModeSwitcher() {
  const [chatMode, setChatMode] = useChatModeState((state) => [
    state.chatMode,
    state.setChatMode,
  ]);

  const handleModeChange = useCallback(
    (chatMode: ChatMode) => {
      console.log(chatMode);
      setChatMode(chatMode);
    },
    [chatMode]
  );

  return (
    <MdOutlinedSegmentedButtonSet className={styles.modes}>
      <MdOutlinedSegmentedButton
        label="闲聊模式"
        onClick={() => handleModeChange("chat")}
        selected={chatMode === "chat"}
      />
      <MdOutlinedSegmentedButton
        label="知识问答"
        onClick={() => handleModeChange("query")}
        selected={chatMode === "query"}
      />
    </MdOutlinedSegmentedButtonSet>
  );
}
