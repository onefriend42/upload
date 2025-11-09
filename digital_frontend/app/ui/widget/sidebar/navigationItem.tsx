import { MdListItem } from "react-material-web";
import styles from "./navigationItem.module.css";
import clsx from "clsx";
import "./navigationItem-activated-static.css";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Url } from "next/dist/shared/lib/router/router";

export default function NavigationItem({
  icon,
  text,
  href,
}: {
  icon: string;
  text: string;
  href: Url;
}) {
  const pathName = usePathname();

  return (
    <>
      <Link className={styles.container} href={href}>
        <MdListItem
          className={clsx(styles["navigation-wrapper"], {
            activated: pathName === href,
          })}
          type="link"
        >
          <div className={styles["navigation-item"]}>
            <span className="material-symbols-outlined">{icon}</span>
            <span className={styles.text}>{text}</span>
          </div>
        </MdListItem>
      </Link>
    </>
  );
}
