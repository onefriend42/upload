import { fetchChatContext, loadPlugins } from "@/app/lib/server/data/data";

import CanvasController from "./CanvasController";

export default async function CanvasDataWrapper({
  isFullScreen,
}: {
  isFullScreen: boolean;
}) {
  // 异步加载数据（如果需要）
  const pluginState = await loadPlugins();
  const chatContext = await fetchChatContext();

  // 直接返回 Client Component，不包裹在 Suspense 中
  // Suspense 边界在 page.tsx 中处理
  return <CanvasController isFullScreen={isFullScreen} />;
}
