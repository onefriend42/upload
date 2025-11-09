import { MdFilledTonalButton, MdIcon } from "react-material-web";
import styles from "./not-found.module.css";
import Link from "next/link";

export default function NotFound() {
  return (
    <>
      <div className={styles.container}>
        <div className={styles["message-container"]}>
          <h3>404 Not Found</h3>
          <span> | </span>
          <p>这个页面的功能正在开发! 请期待哦</p>
        </div>
        <Link href="/dashboard">
          <MdFilledTonalButton className={styles.back}>
            返回主页
            <MdIcon slot="icon">arrow_back</MdIcon>
          </MdFilledTonalButton>
        </Link>
      </div>
    </>
  );
}
