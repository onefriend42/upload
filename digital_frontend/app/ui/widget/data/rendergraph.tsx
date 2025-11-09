"use client";

import { MdIcon, MdRipple } from "react-material-web";
import styles from "./actionButton.module.css";
import stylesExtra from "./rendergraph.module.css";
import { useCallback } from "react";
import toast from "react-hot-toast";

export function RenderModel({ onClick }: { onClick: () => void }) {
  // 处理生成知识图谱按钮点击
  const handleClick = useCallback(() => {
    // 调用传入的回调函数生成图谱
    if (onClick) {  
      onClick();  
    }
    
    // 显示成功提示
    toast.success(
      (t) => (
        <div className={stylesExtra.toast}>
          知识图谱已生成
        </div>
      ),
      {
        duration: 2000,
        style: {
          borderRadius: "24px",
          background: "var(--md-sys-color-tertiary-container, #333)",
          color: "var(--text-color)",
        },
      }
    );
  }, [onClick]);

  return (
    <div className={styles["action-button-container"]}>
      <MdRipple className={styles.ripple} />
      <button onClick={handleClick} className={styles["action-button"]}>
        <MdIcon slot="icon">play_arrow</MdIcon>
        生成知识图谱
      </button>
    </div>
  );
}
