import { fetchUserData } from "@/app/lib/server/data/data";
import Welcome from "@/app/ui/widget/profile/Welcome";
import SidebarControllerWrapper from "@/app/ui/widget/sidebar/sidebarControllerWrapper";
import { MdElevatedButton, MdIcon } from "react-material-web";
import styles from "./profile.module.css";

export default async function Page() {
  const userName = await fetchUserData();
  return (
    <div className={styles.content}>
      <header className={styles.header}>
        <div className={styles.welcome}>
          <div className={styles.logoSide}>
            <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
            <h3 style={{ fontSize: "36px" }}>LOGO</h3>
          </div>
          <Welcome
            error={userName.errorMsg || null}
            userName={"AllOfUS❤️"}
          ></Welcome>
          <h3>我们的第n位用户</h3>
        </div>
        <div className={styles["logout-contain"]}>
          <MdElevatedButton className={styles.logout}>
            <MdIcon slot="icon">logout</MdIcon>
            <span>登出</span>
          </MdElevatedButton>
        </div>
      </header>

      <main className={styles.main}>
        <div className={styles.basedata}>
          <h2>用户基本数据</h2>
        </div>
        <div className={styles.digitalhuman}>
          <h2>用户所拥有的数字人</h2>
        </div>
      </main>
    </div>
  );
}
