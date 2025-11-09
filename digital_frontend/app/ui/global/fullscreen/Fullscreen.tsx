"use client";

import { SelectableAvatar } from "@/app/lib/server/types/definitions";
import { AnimatePresence, motion } from "framer-motion";
import { useState } from "react";
import CreateRole from "../../widget/data/CreateRole";
import styles from "./Fullscreen.module.css";

export default function Fullscreen({
  selectableAvatars,
}: {
  selectableAvatars: SelectableAvatar[];
}) {
  const [isFullscreen, setIsFullscreen] = useState(false);

  return (
    <div className={styles["fullscreenContainer"]}>
      {!isFullscreen && (
        <motion.div layoutId="fullscreen">
          <CreateRole
            selectableAvatars={selectableAvatars}
            handleFullScreen={() => {
              setIsFullscreen(true);
            }}
            isFullScreen={isFullscreen}
          />
        </motion.div>
      )}
      {isFullscreen && (
        <div className={styles["fullscreen-wrapper"]}>
          <AnimatePresence>
            <motion.div
              className={styles.fullscreenContent}
              layoutId="fullscreen"
            >
              <CreateRole
                selectableAvatars={selectableAvatars}
                handleFullScreen={() => {
                  setIsFullscreen(false);
                }}
                isFullScreen={isFullscreen}
              />
            </motion.div>
          </AnimatePresence>
        </div>
      )}
    </div>
  );
}
