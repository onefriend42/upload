//客户端组件, 用于控制侧栏

"use client";

import { useSidebarState } from "@/app/lib/client/states/states";
import SidebarController, { SidebarControlType } from "./sidebarController";
import useWindow from "@/app/lib/client/hooks/useWindow";

export default function SidebarControllerWrapper({
  type,
}: {
  type: SidebarControlType;
}) {
  let shouldDisplay = false;
  const [sidebarVisible] = useSidebarState((state) => [state.sidebarVisible]);
  if (sidebarVisible && type === "collapse") {
    shouldDisplay = true;
  } else if (!sidebarVisible && type === "expand") {
    shouldDisplay = true;
  }
  const { isWidthSufficient } = useWindow();

  return (
    <>
      {isWidthSufficient && shouldDisplay && <SidebarController type={type} />}
    </>
  );
}
