import { MdOutlinedButton } from "react-material-web";
import styles from "./SwitchButton.module.css";

export default function SwitchButton({
  setIsRegistering,
  isRegistering,
}: {
  setIsRegistering: (isRegistering: boolean) => void;
  isRegistering: boolean;
}) {
  return (
    <MdOutlinedButton
      className={styles.toggleButton}
      onClick={() => setIsRegistering(!isRegistering)}
    >
      {isRegistering ? "已有账号？去登录" : "没有账号？去注册"}
    </MdOutlinedButton>
  );
}
