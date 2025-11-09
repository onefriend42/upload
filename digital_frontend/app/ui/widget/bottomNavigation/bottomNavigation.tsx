"use client";

import { navigations_stable } from "@/app/lib/server/seeding-data/placeholder-data";
import styles from "./bottomNavigation.module.css";
import NavigationItem from "./navigationItem";
import clsx from "clsx";
import { usePathname } from "next/navigation";

export default function BottomNavigation() {
  const pathName = usePathname();
  return (
    <div className={styles["bottom-navigation"]}>
      {navigations_stable.map(({ icon, text, href }) => (
        <div
          className={clsx({
            "bottom-activated": pathName === href,
          })}
          key={icon + text}
        >
          <NavigationItem icon={icon} label={text} href={href}></NavigationItem>
        </div>
      ))}
    </div>
  );
}
