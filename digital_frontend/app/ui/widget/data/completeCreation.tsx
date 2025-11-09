"use client";

import { useRouter } from "next/navigation";
import { useCallback } from "react";
import { MdIcon, MdOutlinedButton, MdRipple } from "react-material-web";
import styles from "./actionButton.module.css";
import stylesExtra from "./completeCreation.module.css";
//0. 导入toast库, 用于使用toast提示信息框
import { useFormState } from "@/app/lib/client/states/states";
import toast from "react-hot-toast";

export function FinishBuild() {
  const router = useRouter();
  const formRef = useFormState((state) => state.formRef);

  //创建一个回调函数, 用户处理点击"创建完成"按钮的事件
  const handleClick = useCallback(
    async (e: React.MouseEvent) => {
      formRef?.requestSubmit();

      //1. 弹出一条提示信息，用于询问用户是否要跳转到聊天页面
      toast.success(
        //2. 使用(t) => ()回调函数进行自定义显示的内容
        (t) => (
          <div className={stylesExtra.toast}>
            创建完成, 要马上开始聊天吗?
            <MdOutlinedButton
              className={stylesExtra["toast-icon"]}
              onClick={() => {
                toast.dismiss(t.id);
                router.push("/dashboard/scene/chat");
              }}
            >
              <MdIcon slot="icon">rocket_launch</MdIcon>
              开始吧!
            </MdOutlinedButton>
          </div>
        ),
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
    },
    [formRef]
  );

  return (
    <div className={styles["action-button-container"]}>
      <MdRipple className={styles.ripple} />
      <button onClick={handleClick} className={styles["action-button"]}>
        <MdIcon slot="icon">play_arrow</MdIcon>
        完成创建
      </button>
    </div>
  );
}
