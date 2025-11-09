"use client";
import { MdIconButton, MdIcon } from "react-material-web";
import CanvasPanel from "./CanvasPanel";
import styles from "./CanvasController.module.css";

import FullScreenController from "./FullScreenController";

export default function CanvasController({
  isFullScreen,
}: {
  isFullScreen: boolean;
}) {
  return (
    <>
      <div className={styles.canvas}>
        <CanvasPanel isFullScreen={isFullScreen}></CanvasPanel>
      </div>
      <div className={styles["scene-actions"]}>
        <MdIconButton>
          <MdIcon>photo_camera</MdIcon> {/* 截图按钮 */}
        </MdIconButton>
        <FullScreenController setTo={true} />
        <MdIconButton>
          <MdIcon>volume_up</MdIcon> {/* 声音开关按钮 */}
        </MdIconButton>
      </div>
    </>
  );
}
