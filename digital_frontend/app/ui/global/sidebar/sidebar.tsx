import Image from "next/image";
import { MdDivider } from "react-material-web";
import styles from "./sidebar.module.css";

import {
  avatar,
  navigations_experimental,
  navigations_stable,
  user_data,
  user_link,
} from "@/app/lib/server/seeding-data/placeholder-data";
import SidebarControllerWrapper from "../../widget/sidebar/sidebarControllerWrapper";
import SidebarPartialBottom from "./partial-bottom";
import Navigations from "../../widget/sidebar/navigations";
import LinkItem from "../linking/linkitem";

//侧边栏组件
export default function Sidebar() {
  return (
    <div className={styles.container}>
      <div className={styles["controller-container"]}>
        <SidebarControllerWrapper type="collapse" />
      </div>
      <div className={styles.navigations}>
        <LinkItem href={user_link.href}>
          <div className={styles["user-container"]}>
            <Image className={styles.avatar} src={avatar} alt="avatar"></Image>
            <div className={styles["user-info"]}>
              <span>{user_data.name}</span>
              <span>{`拥有${user_data.characters_hold}个数字人`}</span>
            </div>
            <div className={styles.notifications}>
              <span className="material-symbols-outlined">notifications</span>
            </div>
          </div>
        </LinkItem>
        <div className={styles["main-navigation-items-container"]}>
          <div>
            <Navigations linkItems={navigations_stable} />
          </div>
          <div style={{ padding: "8px" }}>
            <MdDivider />
          </div>
          <div>
            <Navigations linkItems={navigations_experimental} />
          </div>
        </div>
        <SidebarPartialBottom />
      </div>
    </div>
  );
}
