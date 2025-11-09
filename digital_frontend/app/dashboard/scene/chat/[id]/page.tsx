import { navigations_stable } from "@/app/lib/server/seeding-data/placeholder-data";//导航数据
import CanvasLoadingSkeleton from "@/app/ui/global/loading/CanvasLoadingSkeleton";//加载动画
import AvatarSwitcher from "@/app/ui/widget/chat/AvatarSwitcher";//头像切换器
import CanvasDataWrapper from "@/app/ui/widget/chat/CanvasLoader";//画布加载器
import ChatModeSwitcher from "@/app/ui/widget/chat/ChatModeSwitcher";//聊天模式切换器
import ChatWindow from "@/app/ui/widget/chat/ChatWindow";//聊天窗口
import SidebarControllerWrapper from "@/app/ui/widget/sidebar/sidebarControllerWrapper";//侧边栏控制器包装器
import { Suspense } from "react";//异步组件
import { MdIcon } from "react-material-web";//图标组件
import styles from "./chat.module.css";//样式

// TODO: 添加动态路由功能，以便基于角色 ID 确定当前交互的角色
export default function Page({
  params,
  searchParams,
}: {
  params: { id: string };
  searchParams: { [key: string]: string | string[] | undefined };
}) {
  let isFullScreen;
  if (searchParams?.isFullScreen === "true") {
    isFullScreen = true;
  } else {
    isFullScreen = false;
  }
  const avatar_id = params.id as string;
  console.log(avatar_id);
  {
    /*TODO: 解决未指定角色问题*/
  }
  if (!avatar_id) {
    return <div>请选择一个角色</div>;
  }
  return (
    <>
      <div className={styles.content}>
        <div className={styles["interact-container"]}>
          <header className={styles.header}>
            <div className={styles.title}>
              {!isFullScreen && (
                <SidebarControllerWrapper type="expand"></SidebarControllerWrapper>
              )}
              {/* 侧边栏控制器 */}
              <MdIcon>{navigations_stable[1].icon}</MdIcon> {/* 导航图标 */}
              <h2>{navigations_stable[1].text}</h2> {/* 导航文本 */}
            </div>
            <div className={styles.actions}>
              <ChatModeSwitcher />
              <AvatarSwitcher params={[{ id: "" }]} />
            </div>
          </header>
          <main className={styles.scene}>
            {/* 临时移除 Suspense 测试 - 如果 CanvasDataWrapper 是 async，可能需要保留 */}
            <CanvasDataWrapper
              isFullScreen={isFullScreen}
            ></CanvasDataWrapper>
          </main>
        </div>
        <section className={styles["chat-container"]}>
          {!isFullScreen && <ChatWindow activeAvatarId={avatar_id} />}
        </section>
      </div>
    </>
  );
}
