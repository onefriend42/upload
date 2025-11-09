import { MdIcon, MdIconButton } from "react-material-web";
import styles from "./navigationItem.module.css";
import "./bottomNavigation-static.css";
import Link from "next/link";
import { Url } from "next/dist/shared/lib/router/router";

export default function NavigationItem({
  icon,
  label,
  href,
}: {
  icon: string;
  label: string;
  href: Url;
}) {
  return (
    <Link className={styles.container} href={href}>
      <MdIconButton>
        <MdIcon>{icon}</MdIcon>
      </MdIconButton>
      <span className={styles.label}>{label}</span>
    </Link>
  );
}
