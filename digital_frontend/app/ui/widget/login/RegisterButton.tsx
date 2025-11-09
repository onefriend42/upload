"use client";

import { MdFilledTonalButton } from "react-material-web";
import styles from "./RegisterButton.module.css";
import { useRouter } from "next/navigation";

export default function RegisterButton() {
  const router = useRouter();

  return (
    <MdFilledTonalButton className={styles["register-button"]}>
      注册
    </MdFilledTonalButton>
  );
}
