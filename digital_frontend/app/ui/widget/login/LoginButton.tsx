"use client";

import { MdFilledTonalButton } from "react-material-web";
import styles from "./LoginButton.module.css";
import { useRouter } from "next/navigation";

export default function LoginButton() {
  const router = useRouter();

  return (
    <MdFilledTonalButton
      className={styles["login-button"]}
      // onClick={() => router.push("/dashboard")}
    >
      登录
    </MdFilledTonalButton>
  );
}
