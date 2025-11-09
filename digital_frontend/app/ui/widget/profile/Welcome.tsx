"use client";

import { MdIcon } from "react-material-web";
import styles from "./Welcome.module.css";
import { useCallback, useEffect } from "react";
import toast from "react-hot-toast";
export default function Welcome({
  error,
  userName,
}: {
  error: string | null;
  userName: string;
}) {
  useEffect(() => {
    if (error) {
      handleNullUserName(error);
    }
    return () => {};
  }, []);

  const handleNullUserName = useCallback((error: string) => {
    toast.error(
      //2. 使用(t) => ()回调函数进行自定义显示的内容
      (t) => <div className={styles.toast}>{error}</div>,
      //3. 设置额外参数和toast的样式
      {
        duration: 6000,
        style: {
          borderRadius: "24px",
          background: "var(--md-sys-color-tertiary-container, #333)",
          color: "var(--text-color)",
        },
      }
    );
  }, []);

  return (
    <div className={styles["welcome-contain"]}>
      <MdIcon className={styles.coffee}>coffee</MdIcon>
      <h2>欢迎回来, {userName}</h2>
    </div>
  );
}
