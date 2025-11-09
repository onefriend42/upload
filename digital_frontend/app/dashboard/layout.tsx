"use client";

import clsx from "clsx";
import { motion } from "framer-motion";
import { signOut } from "next-auth/react";
import { useEffect } from "react";
import { Toaster } from "react-hot-toast";
import useWindow from "../lib/client/hooks/useWindow";
import { useSidebarState } from "../lib/client/states/states";
import Sidebar from "../ui/global/sidebar/sidebar";
import BottomNavigation from "../ui/widget/bottomNavigation/bottomNavigation";
import { dashboardConfig } from "./config";
import "./dashboard-static.css";
import styles from "./dashboard.module.css";
export const experimental_ppr = true;

export default function Layout({ children }: { children: React.ReactNode }) {
  const { isWidthSufficient } = useWindow();
  const [isSidebarVisible] = useSidebarState((state) => [state.sidebarVisible]);
  const isFullScreen = false; //useSearchParams().get("isFullScreen") === "true";
  useEffect(() => {
    if (dashboardConfig.enableAutoLogout) {
      const handleUnload = () => {
        signOut({ redirect: false }); // 注销时不重定向，只清除会话
      };

      window.addEventListener("beforeunload", handleUnload);

      return () => {
        window.removeEventListener("beforeunload", handleUnload);
      };
    }
  }, []);
  return (
    <div
      className={clsx(styles.container, {
        "sidebar-visible-container":
          isWidthSufficient && isSidebarVisible && !isFullScreen,
        "sidebar-invisible-container":
          !(isWidthSufficient && isSidebarVisible) || isFullScreen,
      })}
      id="root"
    >
      <div className={styles["sidebar-container"]}>
        {isWidthSufficient && isSidebarVisible && !isFullScreen && (
          <Sidebar></Sidebar>
        )}
      </div>
      <motion.div
        className={clsx(styles["content-container"], {
          "content-container-md": !isWidthSufficient,
        })}
      >
        <div className={styles.content}>{children}</div>
      </motion.div>
      {!isWidthSufficient && <BottomNavigation />}
      <Toaster position="bottom-right" />
    </div>
  );
}
