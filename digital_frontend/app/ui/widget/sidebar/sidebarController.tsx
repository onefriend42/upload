import { useSidebarState } from "@/app/lib/client/states/states";
import { MdIcon, MdIconButton } from "react-material-web";

export type SidebarControlType = "collapse" | "expand";

//侧边栏开关控制组件
export default function SidebarController({
  type,
}: {
  type: SidebarControlType;
}) {
  const [setSidebarAvailable] = useSidebarState((state) => [
    state.setSidebarVisible,
  ]);

  return (
    <MdIconButton
      aria-label={type === "expand" ? "打开左侧栏" : "关闭左侧栏"}
      onClick={() => {
        setSidebarAvailable(type === "expand" ? true : false);
      }}
    >
      <MdIcon>
        {type === "expand" ? "left_panel_open" : "left_panel_close"}
      </MdIcon>
    </MdIconButton>
  );
}
