import { navigations_experimental } from "@/app/lib/server/seeding-data/placeholder-data";
import SidebarControllerWrapper from "@/app/ui/widget/sidebar/sidebarControllerWrapper";
import { MdAssistChip, MdIcon, MdIconButton } from "react-material-web";
import styles from "./live.module.css";

export default function Page() {
  return (
    <div className={styles.content}>
      <header className={styles.header}>
        <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
        <MdAssistChip label="正在直播">
          <MdIcon slot="icon">radio_button_checked</MdIcon>
        </MdAssistChip>
        <MdIcon>{navigations_experimental[0].icon}</MdIcon>
        <h2>{navigations_experimental[0].text}</h2>
      </header>
      <main className={styles.scene}>
        {/*TODO: 数字人显示的画布*/}
        <div className={styles.canvas}></div>
        <div className={styles["scene-actions"]}>
          <MdIconButton>
            <MdIcon>photo_camera</MdIcon> {/*TODO: 截图功能*/}
          </MdIconButton>
          <MdIconButton>
            <MdIcon>center_focus_strong</MdIcon> {/*TODO: 相机聚焦机制 */}
          </MdIconButton>
          <MdIconButton>
            <MdIcon>volume_up</MdIcon> {/*TODO: 开关声音机制 */}
          </MdIconButton>
        </div>
        <div className={styles.caption}>
          {"<输出字幕>"}
          Lorem ipsum dolor sit amet, consectetur adipisicing elit. Nulla
          blanditiis laborum deserunt nemo, optio doloremque cum consequatur
          doloribus beatae at tenetur culpa, ex eveniet amet distinctio eaque.
          Obcaecati, aut reiciendis?
        </div>
      </main>
    </div>
  );
}
