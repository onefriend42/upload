"use client";

import useWindow from "@/app/lib/client/hooks/useWindow";
import styles from "./description.module.css";

export default function Description() {
  const { isWidthSufficient } = useWindow();

  return (
    isWidthSufficient && (
      <div className={styles.description}>
        <h3>测试选中的选项</h3>
        <p>选项描述</p>
      </div>
    )
  );
}
