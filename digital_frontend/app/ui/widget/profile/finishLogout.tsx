"use client";

import { MdElevatedButton, MdIcon, MdOutlinedButton } from "react-material-web";
import styles from "./finishLogout.module.css";
import { useRouter } from "next/navigation";
import { useCallback } from "react";
//0. 导入toast库, 用于使用toast提示信息框
import toast from "react-hot-toast";

export function FinishLogout() {
  const router = useRouter();

  const handleClick = useCallback((e: React.MouseEvent) => {
    toast.success(
      (t) => (
        <div className={styles.toast}>
          成功登出
          <MdOutlinedButton
            className={styles["toast-icon"]}
            onClick={() => {
              toast.dismiss(t.id);
              router.push("app/login-page");
            }}
          >
            <MdIcon slot="icon">login</MdIcon>
            重新登陆
          </MdOutlinedButton>
        </div>
      ),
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
    <>
      <MdElevatedButton
        className={styles["launch-button"]}
        onClick={handleClick}
      >
        <MdIcon slot="icon">check</MdIcon>
      </MdElevatedButton>
    </>
  );
}
