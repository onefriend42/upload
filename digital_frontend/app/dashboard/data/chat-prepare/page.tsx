import { getSelectableAvatar } from "@/app/lib/server/actions/data-fetch";
import {
  chat_objects,
  indirect_links,
  plugin_list,
} from "@/app/lib/server/seeding-data/placeholder-data";
import Fullscreen from "@/app/ui/global/fullscreen/Fullscreen";
import LaunchChat from "@/app/ui/widget/data/launchChat";
import SidebarControllerWrapper from "@/app/ui/widget/sidebar/sidebarControllerWrapper";
import { MdIcon } from "react-material-web";
import styles from "./chat-prepare.module.css";
import ChatConfig from "@/app/ui/widget/data/ChatConfig";

export default async function Page() {
  const selectableAvatars = await getSelectableAvatar();

  return (
    <div className={styles.content}>
      <header className={styles.header}>
        <div className={styles.title}>
          <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
          <MdIcon>{indirect_links[0].icon}</MdIcon>
          <h2>{indirect_links[0].text}</h2>
        </div>
        <div className={styles["action-start"]}>
          <LaunchChat />
        </div>
      </header>
      <main className={styles["config-container"]}>
        <div className={styles.config}>
          <Fullscreen selectableAvatars={selectableAvatars}></Fullscreen>
          <ChatConfig chat_objects={chat_objects} plugin_list={plugin_list} />
        </div>
      </main>
    </div>
  );
}
