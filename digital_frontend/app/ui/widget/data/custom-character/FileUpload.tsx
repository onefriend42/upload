"use client";

import { UploadModelType } from "@/app/lib/client/types/ui-definitions";
import React, {
  ChangeEvent,
  DragEvent,
  useMemo,
  useRef,
  useState,
} from "react";
import { MdIcon } from "react-material-web";
import styles from "./FileUpload.module.css";

export default function FileUpload({
  type,
  passFile,
  onFbxGenerated,
}: {
  type: UploadModelType;
  passFile?: (file: File) => void;
  onFbxGenerated?: (fbxPath: string) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState<boolean>(false);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [generationStatus, setGenerationStatus] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const typeFormats = useMemo<string[][]>(
    () => [[" .png", ".jpg", ".jpeg"], [" .vrm"], [".wav", ".mp3", ".ogg", ".flac", ".m4a"], [".txt"]],
    []
  );

  const getFormats = (type: UploadModelType) => {
    switch (type) {
      case "image":
        return typeFormats[0];
      case "vrm":
        return typeFormats[1];
      case "audio":
        return typeFormats[2];
      case "text":
        return typeFormats[3];
      default:
        return [];
    }
  };

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      passFile && passFile(selectedFile);
      
      // 如果是图片类型，调用SMPLitex服务生成FBX模型
      if (type === "image") {
        await generateFbxFromImage(selectedFile);
      }
    }
  };

  const generateFbxFromImage = async (imageFile: File) => {
    try {
      setIsGenerating(true);
      setGenerationStatus("正在上传图片...");
      
      const formData = new FormData();
      formData.append('file', imageFile);
      
      console.log("🎨 开始调用SMPLitex服务生成FBX模型...");
      const response = await fetch('http://localhost:5555/generate_avatar_from_image', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: '未知错误' }));
        throw new Error(errorData.error || `HTTP ${response.status}`);
      }
      
      const result = await response.json();
      
      if (result.status === 'SUCCESS') {
        console.log("✅ FBX模型生成成功:", result.fbx_model);
        setGenerationStatus("✅ FBX模型生成成功！");
        
        // 通知父组件FBX路径
        if (onFbxGenerated) {
          onFbxGenerated(result.fbx_model);
        }
      } else {
        throw new Error(result.error || result.msg || '生成失败');
      }
    } catch (error) {
      console.error("❌ 生成FBX模型失败:", error);
      setGenerationStatus(`❌ 生成失败: ${error instanceof Error ? error.message : String(error)}`);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragActive(true);
  };

  const handleDragLeave = () => {
    setDragActive(false);
  };

  const handleDrop = async (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      setFile(droppedFile);
      passFile && passFile(droppedFile);
      
      // 如果是图片类型，调用SMPLitex服务生成FBX模型
      if (type === "image") {
        await generateFbxFromImage(droppedFile);
      }
    }
  };

  const handleButtonClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className={styles.container}>
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`${styles.dropZone} ${dragActive ? styles.active : ""}`}
      >
        <MdIcon className={styles.icon}>draft</MdIcon>
        <div className={styles.uploadText}>
          <p style={{fontSize: "20px"}}>拖拽一个文件到这里</p>
          <p style={{fontSize: "14px"}}>或 <span className={styles.clickableText} onClick={handleButtonClick}>点击上传</span></p>
        </div>
        <input
          ref={fileInputRef}
          type="file"
          onChange={handleFileChange}
          className={styles.fileInput}
          onClick={(e) => {
            e.stopPropagation();
          }}
        />
      </div>

      <p style={{fontSize: "16px" , fontWeight: "bolder" , marginTop: "14px"}}>支持的文件格式: {getFormats(type).join(", ")}</p>
      {/*TODO: 从父组件获取*/}
      {file && (
        <div className={styles.fileInfo}>
          <p>已选择: {file.name}</p>
        </div>
      )}
      {isGenerating && (
        <div style={{marginTop: "10px", padding: "10px", backgroundColor: "#f0f0f0", borderRadius: "4px"}}>
          <p style={{fontSize: "14px", color: "#666"}}>{generationStatus || "正在生成FBX模型..."}</p>
        </div>
      )}
      {generationStatus && !isGenerating && (
        <div style={{marginTop: "10px", padding: "10px", backgroundColor: generationStatus.includes("✅") ? "#e8f5e9" : "#ffebee", borderRadius: "4px"}}>
          <p style={{fontSize: "14px", color: generationStatus.includes("✅") ? "#2e7d32" : "#c62828"}}>{generationStatus}</p>
        </div>
      )}
    </div>
  );
}
