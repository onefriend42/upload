"use client";

import useWindow from "@/app/lib/client/hooks/useWindow";
import styles from "./sidebar.module.css";
import ThemeController from "../../widget/sidebar/themeController";
import {
  announcement_part1,
  announcement_part2,
  navigations_addtion,
  navigations_card_addition,
  stableDiffusion,
} from "@/app/lib/server/seeding-data/placeholder-data";
import Navigations from "../../widget/sidebar/navigations";
import Link from "next/link";
import { MdFilledCard } from "react-material-web";
import Image from "next/image";

export default function SidebarPartialBottom() {
  const { isHeightSufficient } = useWindow();

  return (
    <div className={styles.bottom}>
      <div className={styles.theming}>
        <ThemeController />
      </div>
      <div>
        {isHeightSufficient ? (
          <MdFilledCard className={styles.announcement}>
            <Link href={navigations_card_addition[0].href}>
              <div className={styles["announcement-content"]}>
                <span>{announcement_part1}</span>
                <span>{announcement_part2}</span>
                <Image
                  src={stableDiffusion}
                  alt={"stable diffusion"}
                  className={styles["announcement-image"]}
                ></Image>
              </div>
            </Link>
          </MdFilledCard>
        ) : (
          <div className={styles["announcement-md"]}>
            <Navigations linkItems={navigations_card_addition} />
          </div>
        )}
      </div>
      <div className={styles["bottom-navigation-items-container"]}>
        <Navigations linkItems={navigations_addtion} />
      </div>
    </div>
  );
}
