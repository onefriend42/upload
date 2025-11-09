"use client";

import ModelCreationForm from "@/app/ui/widget/custom-character/ModelCreationForm";
import { FinishBuild } from "@/app/ui/widget/data/completeCreation";
import SidebarControllerWrapper from "@/app/ui/widget/sidebar/sidebarControllerWrapper";
import { MdIcon } from "react-material-web";
import styles from "./custom-character.module.css";
import { useState } from "react";

interface VoiceConfig {
  refer_wav_path: string;
  refer_text: string;
  refer_language: string;
}

export default function Page() {
  const [voiceConfig, setVoiceConfig] = useState<VoiceConfig>({
    refer_wav_path: "",
    refer_text: "",
    refer_language: "中文"
  });

  const handleVoiceConfigUpdate = (config: VoiceConfig) => {
    setVoiceConfig(config);
  };

  return (
    <div className={styles.content}>
      <header className={styles.header}>
        <div className={styles.title}>
          <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
          <MdIcon className={styles.build}>build</MdIcon>
          <h2>自定义角色</h2>
        </div>
        <div className={styles["action-finish"]}>
          <FinishBuild />
        </div>
      </header>
      <main>
        <ModelCreationForm onVoiceConfigUpdate={handleVoiceConfigUpdate} />
      </main>
    </div>
  );
}
