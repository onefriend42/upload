"use client";

import styles from "./PromptInput.module.css";
import {
  MdFilledIconButton,
  MdIcon,
  MdOutlinedTextField,
} from "react-material-web";
import { useState } from "react";

export default function PromptInput({
  onSubmit,
}: {
  onSubmit: (prompt: string) => Promise<void>;
}) {
  const [prompt, setPrompt] = useState<string>("");

  const handleSubmit = () => {
    if (prompt.trim()) {
      onSubmit(prompt);
      setPrompt("");
    }
  };

  return (
    <>
      <MdOutlinedTextField
        placeholder="在这里输入来聊天..."
        className={styles["text-input"]}
        type="text"
        value={prompt}
        onInput={(e) => setPrompt((e.target as HTMLInputElement).value)}
        onKeyPress={(e) => e.key === "Enter" && handleSubmit()}
      />
      <MdFilledIconButton className={styles["voice-input"]}>
        <MdIcon>mic</MdIcon>
      </MdFilledIconButton>
    </>
  );
}
