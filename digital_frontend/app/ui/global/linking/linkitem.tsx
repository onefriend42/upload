"use client";
import styles from "./linkitem.module.css";
import "./navigationItem-activated-static.css";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Url } from "next/dist/shared/lib/router/router";
import clsx from "clsx";

export default function LinkItem({
  children,
  href,
}: {
  children: React.ReactNode;
  href: Url;
}) {
  const pathName = usePathname();
  return (
    <>
      <Link
        className={clsx(styles[styles.container], {
          LinkItemActivated: pathName === href,
        })}
        href={href}
      >
        {children}
      </Link>
    </>
  );
}
