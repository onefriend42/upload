//客户端组件, 用于导航
"use client";

import { MdList } from "react-material-web";
import NavigationItem from "./navigationItem";
import { LinkItem } from "@/app/lib/server/types/definitions";

export default function Navigations({ linkItems }: { linkItems: LinkItem[] }) {
  return (
    <MdList>
      {linkItems.map((item) => (
        <NavigationItem
          key={item.icon + item.text}
          icon={item.icon}
          text={item.text}
          href={item.href}
        ></NavigationItem>
      ))}
    </MdList>
  );
}
