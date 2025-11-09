"use client";

import { useState } from "react";
import { MdElevatedCard, MdIcon } from "react-material-web";
import styles from "./ImageDisplay.module.css";

export default function ImageDisplay({ file }: { file: File | null }) {
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  return (
    <div className={styles.container}>
      <MdElevatedCard className={styles.card}>
        {!imageUrl && (
          <div className={styles["preview-placeholder"]}>
            <MdIcon style={{ fontSize: '48px', marginBottom: '16px' }}>image</MdIcon>
            <span>已上传的图片将会显示在这里</span>
            <span style={{ fontSize: '14px', marginTop: '8px', opacity: 0.7 }}>支持 PNG、JPG、JPEG 格式</span>
          </div>
        )}
        {imageUrl && (
          <img 
            src={imageUrl} 
            alt="预览图片"
            className={styles["preview-image"]}
          />
        )}
      </MdElevatedCard>
    </div>
  );
}
