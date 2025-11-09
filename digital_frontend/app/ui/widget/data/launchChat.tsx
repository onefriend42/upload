"use client";

import { MdIcon, MdRipple } from "react-material-web";
import styles from "./actionButton.module.css";
import { useRouter } from "next/navigation";
import { useActiveAvatarState } from "@/app/lib/client/states/states";

export default function LaunchChat() {
  const router = useRouter();
  const [activeAvatar] = useActiveAvatarState((state) => [state.avatar_id]);

  return (
    <div className={styles["action-button-container"]}>
      <MdRipple className={styles.ripple} />
      <button
        onClick={() => router.push(`/dashboard/scene/chat/${activeAvatar}`)}
        className={styles["action-button"]}
      >
        <MdIcon slot="icon">play_arrow</MdIcon>
        启动聊天
      </button>
    </div>
  );
}
