"use client";

import { useFormState, useVoiceConfigState,useAudioDescriptionState } from "@/app/lib/client/states/states";
import createCharacter from "@/app/lib/server/actions/create-character";
import { useEffect, useRef, useState } from "react";
import {
  MdIcon,
  MdOutlinedIconButton,
  MdOutlinedTextField,
  MdPrimaryTab,
  MdTabs,
  MdElevatedCard,
  MdOutlinedSelect,
  MdSelectOption
} from "react-material-web";
import FileUpload from "../data/custom-character/FileUpload";
import ImageDisplay from "../data/custom-character/ImageDisplay";
import ModelDisplay from "../data/custom-character/ModelDisplay";
import styles from "./ModelCreationForm.module.css";

// 添加语音配置类型
interface VoiceConfig {
  refer_wav_path: string;
  refer_text: string;
  refer_language: string;
}

interface ModelCreationFormProps {
  onVoiceConfigUpdate: (config: VoiceConfig) => void;
}

export default function ModelCreationForm({ onVoiceConfigUpdate }: ModelCreationFormProps) {
  //由于Tabs组件只支持传入index, 这里不得不使用数字来表示, 请注意
  //0: image, 1: vrm
  const [selectedUploadMode, setSelectedUploadMode] = useState<number>(0);
  const _formRef = useRef<HTMLFormElement | null>(null);
  const setFormRef = useFormState((state) => state.setFormRef);
  const [fbxModelPath, setFbxModelPath] = useState<string | null>(null);
  const [vrmModelFile, setVrmModelFile] = useState<File | null>(null);
  
  // 使用全局语音配置状态
  const { voiceConfig, setVoiceConfig, updateVoiceConfig, resetVoiceConfig } = useVoiceConfigState();

  const description = useAudioDescriptionState((state) => state.description);
  const setDescription = useAudioDescriptionState((state) => state.setDescription);
  const [voiceType, setVoiceType] = useState<string>("中文");

  const handleUploadModeChange = (e: Event) => {
    if (!e.target) {
      return;
    }
    setSelectedUploadMode((e.target as any).activeTabIndex);
  };

  // 存储音频文件对象
  const [audioFile, setAudioFile] = useState<File | null>(null);
  
  // 处理音频文件上传
  const handleAudioUpload = async (file: File) => {
    try {
      console.log("🎵 [前端] 音频文件已选择:", file.name);
      console.log("   文件大小:", file.size, "bytes");
      
      // 保存文件对象，稍后在提交时上传
      setAudioFile(file);
      
      // 更新全局语音配置（临时显示）
      const newConfig = {
        ...voiceConfig,
        refer_wav_path: file.name, // 暂时显示文件名
        refer_language: voiceType
      };
      setVoiceConfig(newConfig);
      onVoiceConfigUpdate(newConfig);
      
      console.log('✅ 音频文件已准备，将在提交时上传到 TTS 服务');
      
    } catch (error) {
      console.error('❌ 处理音频文件错误:', error);
      resetVoiceConfig();
    }
  };

  // 处理语音类型变更
  const handleVoiceTypeChange = (e: Event) => {
    const target = e.target as HTMLSelectElement;
    setVoiceType(target.value);
    // 更新语音配置中的语言类型
    const newConfig = {
      ...voiceConfig,
      refer_language: target.value
    };
    setVoiceConfig(newConfig);
    onVoiceConfigUpdate(newConfig);
  };

  // 处理音频描述更新
  const handleDescriptionChange = (e: Event) => {
    const target = e.target as HTMLTextAreaElement;
    setDescription(target.value);
    // 更新语音配置中的描述文本
    const newConfig = {
      ...voiceConfig,
      refer_text: target.value
    };
    setVoiceConfig(newConfig);
    onVoiceConfigUpdate(newConfig);
  };

  const handleFormSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault(); // 阻止默认表单提交行为
    
    const form = e.currentTarget;
    const formData = new FormData(form);
    
    console.log("========== [前端] 开始提交角色表单 ==========");
    console.log("📝 角色名称:", formData.get('name'));
    console.log("📄 角色描述:", formData.get('description'));
    console.log("🎤 参考文本:", voiceConfig.refer_text);
    console.log("🎵 音频文件:", audioFile?.name);
    console.log("🎨 FBX模型路径:", fbxModelPath);
    console.log("🎭 VRM模型文件:", vrmModelFile?.name);
    
    // 添加参考音频和文本
    if (audioFile) {
      formData.append('referenceAudio', audioFile);
      console.log("✅ 已添加 referenceAudio 到 FormData");
    } else {
      console.log("⚠️ 未选择参考音频文件");
    }
    
    if (voiceConfig.refer_text) {
      formData.append('referenceText', voiceConfig.refer_text);
      console.log("✅ 已添加 referenceText 到 FormData");
    } else {
      console.log("⚠️ 未填写参考文本");
    }
    
    // 添加模型信息
    if (selectedUploadMode === 0 && fbxModelPath) {
      // 上传皮肤模式，使用FBX模型
      formData.append('modelType', 'fbx');
      formData.append('fbxModelPath', fbxModelPath);
      console.log("✅ 已添加 FBX模型路径到 FormData");
    } else if (selectedUploadMode === 1 && vrmModelFile) {
      // 上传VRM模式，使用VRM模型
      formData.append('modelType', 'vrm');
      formData.append('vrmModel', vrmModelFile);
      console.log("✅ 已添加 VRM模型文件到 FormData");
    } else {
      console.log("⚠️ 未选择模型");
    }
    
    // 调用创建角色函数，添加错误处理
    try {
      await createCharacter(formData);
      console.log("========== [前端] 角色表单提交完成 ==========");
    } catch (error) {
      console.error("❌ 创建角色失败:", error);
      // 显示错误提示给用户
      const errorMessage = error instanceof Error ? error.message : "创建角色失败，请稍后再试";
      alert(errorMessage);
      // 不抛出错误，避免触发错误边界
    }
  };

  const handleFbxGenerated = (fbxPath: string) => {
    console.log("📦 收到FBX模型路径:", fbxPath);
    setFbxModelPath(fbxPath);
  };

  const handleVrmFileUpload = (file: File) => {
    setVrmModelFile(file);
  };

  useEffect(() => {
    setFormRef(_formRef.current);
  }, [_formRef]);

  // 添加调试输出
  useEffect(() => {
    console.log('当前语音配置状态:', voiceConfig);
  }, [voiceConfig]);

  return (
    <form ref={_formRef} onSubmit={handleFormSubmit}>
      <div className={styles["basic-container"]}>
        <div className={styles["name-container"]}>
          <h3>起个名字</h3>
          <MdOutlinedTextField name="name" />
        </div>
        <div className={styles["system-prompt-container"]}>
          <div className={styles["system-prompt-title"]}>
            <h3>简单描述一下TA吧</h3>
          </div>
          <MdOutlinedTextField
            type="textarea"
            rows={5}
            cols={10}
            name="description"
          />
        </div>
      </div>
      <div className={styles["audio-container"]}>
        <h3>上传一个声音片段</h3>
        <div className={styles["audio-upload-container"]}>
          <div className={styles["upload-area"]}>
            <FileUpload type={"audio"} passFile={handleAudioUpload}></FileUpload>
          </div>
          <div className={styles["audio-preview"]}>
            <MdElevatedCard className={styles["preview-card"]}>
              <div className={styles["voice-type-selector"]}>
                <div className={styles["voice-type-title"]}>语音类型</div>
                <MdOutlinedSelect
                  className={styles["voice-type-select"]}
                  value={voiceType}
                  name="voice_type"
                  onChange={handleVoiceTypeChange}
                >
                  <MdSelectOption value="中文">中文</MdSelectOption>
                  <MdSelectOption value="日语">日语</MdSelectOption>
                  <MdSelectOption value="韩语">韩语</MdSelectOption>
                  <MdSelectOption value="英语">英语</MdSelectOption>
                </MdOutlinedSelect>
              </div>
              <div className={styles["audio-description-container"]}>
                <div className={styles["audio-description-title"]}>音频描述</div>
                <MdOutlinedTextField
                  className={styles["audio-text-field"]}
                  type="textarea"
                  rows={3}
                  cols={10}
                  name="audio_description"
                value={voiceConfig.refer_text || ''}
                onChange={handleDescriptionChange}
                placeholder="请输入对这段音频的描述...（注意：描述内容必须与音频内容相符）"
                />
              </div>
              {voiceConfig.refer_wav_path && (
                <div className={styles["audio-info"]}>
                  <p>已上传音频文件路径: {voiceConfig.refer_wav_path}</p>
                </div>
              )}
            </MdElevatedCard>
          </div>
        </div>
      </div>
      <div className={styles["model-container"]}>
        <h3>上传模型</h3>
        <div className={styles.sheader}>
          <MdTabs
            className={styles.MdPrimaryTabs}
            onChange={handleUploadModeChange}
          >
            <MdPrimaryTab>上传皮肤</MdPrimaryTab>
            <MdPrimaryTab>上传VRM模型</MdPrimaryTab>
          </MdTabs>
        </div>
        <div className={styles["model-upload-container"]}>
          <div className={styles["upload-area"]}>
            <FileUpload 
              type={selectedUploadMode === 0 ? "image" : "vrm"} 
              onFbxGenerated={selectedUploadMode === 0 ? handleFbxGenerated : undefined}
              passFile={selectedUploadMode === 1 ? handleVrmFileUpload : undefined}
            />
          </div>
          <div className={styles["model-preview"]}>
            {selectedUploadMode === 0 ? (
              <ImageDisplay file={null} />
            ) : (
              <ModelDisplay />
            )}
          </div>
        </div>
      </div>
    </form>
  );
}
