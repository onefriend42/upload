import { MdCircularProgress } from "react-material-web";
import styles from "./CanvasLoadingSkeleton.module.css";
import { Suspense } from "react";
import LoadingMarkor from "../../widget/chat/LoadingMarkor";
import Image from "next/image";

export default function CanvasLoadingSkeleton() {
  return (
    <div className={styles.canvas}>
      <div className={styles["canvas-loading"]}>
        <div className={styles["canvas-loading-content"]}>
          <MdCircularProgress indeterminate max={1} />
          <span>正在启动聊天</span>
          <div className={styles["loading-indicator"]}>
            <Suspense fallback={<LoadingMarkor />}>
              <Image
                src="/check_circle.svg"
                alt="√"
                width={16}
                height={16}
                className={styles.checkmark}
              ></Image>
            </Suspense>
            加载形象3D模型
          </div>
          <div className={styles["loading-indicator"]}>
            <Suspense fallback={<LoadingMarkor />}>
              <Image
                src="/check_circle.svg"
                alt="√"
                width={16}
                height={16}
                className={styles.checkmark}
              ></Image>
            </Suspense>
            加载插件
          </div>
          <div className={styles["loading-indicator"]}>
            <Suspense fallback={<LoadingMarkor />}>
              <Image
                src="/check_circle.svg"
                alt="√"
                width={16}
                height={16}
                className={styles.checkmark}
              ></Image>
            </Suspense>
            加载聊天上下文
          </div>
        </div>
      </div>
    </div>
  );
}
