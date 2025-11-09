"use client";
import VRMCanvas from "@/app/ui/widget/chat/VRMCanvas";
import { useRef, useEffect, useState, startTransition } from "react";
import FullScreenController from "./FullScreenController";
import styles from "./CanvasPanel.module.css"; // 导入样式模块
import { useParams } from "next/navigation";

// 画布组件
export default function CanvasPanel({
  isFullScreen,
}: {
  isFullScreen: boolean;
}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const params = useParams();
  const avatarId = params?.id as string;
  const [modelUrl, setModelUrl] = useState<string | undefined>(undefined);
  const [modelType, setModelType] = useState<"vrm" | "fbx">("vrm");

  // 获取角色模型信息
  useEffect(() => {
    let isMounted = true; // 添加挂载标志
    
    async function fetchAvatarModel() {
      if (!avatarId) {
        console.log("⚠️ 没有avatarId，使用默认VRM模型");
        if (isMounted) {
          startTransition(() => {
            if (isMounted) {
              setModelUrl(undefined);
              setModelType("vrm");
            }
          });
        }
        return;
      }

      try {
        console.log("🔍 获取角色模型信息:", avatarId);
        const response = await fetch(`/api/avatar/${avatarId}`);
        
        if (!isMounted) return; // 检查是否仍然挂载
        
        if (response.ok) {
          const data = await response.json();
          console.log("✅ 角色数据:", data);
          
          if (!isMounted) return; // 再次检查
          
          // 优先使用fbx_model_path，如果没有则使用avatar_model_id，最后使用默认VRM
          // 使用 startTransition 包装状态更新，避免与 Suspense 冲突
          startTransition(() => {
            if (!isMounted) return;
            
            if (data.fbx_model_path) {
              console.log("🎨 使用FBX模型:", data.fbx_model_path);
              setModelUrl(data.fbx_model_path);
              setModelType("fbx");
            } else if (data.model_type === "fbx" && data.avatar_model_id) {
              console.log("🎨 使用FBX模型(从avatar_model_id):", data.avatar_model_id);
              setModelUrl(data.avatar_model_id);
              setModelType("fbx");
            } else if (data.model_type === "vrm" && data.avatar_model_id) {
              console.log("🎭 使用VRM模型:", data.avatar_model_id);
              setModelUrl(data.avatar_model_id);
              setModelType("vrm");
            } else {
              console.log("🎭 使用默认VRM模型");
              setModelUrl(undefined);
              setModelType("vrm");
            }
          });
        } else {
          if (!isMounted) return;
          console.warn("⚠️ 获取角色信息失败，使用默认VRM模型");
          startTransition(() => {
            if (isMounted) {
              setModelUrl(undefined);
              setModelType("vrm");
            }
          });
        }
      } catch (error) {
        if (!isMounted) return;
        console.error("❌ 获取角色模型信息失败:", error);
        startTransition(() => {
          if (isMounted) {
            setModelUrl(undefined);
            setModelType("vrm");
          }
        });
      }
    }

    fetchAvatarModel();
    
    return () => {
      isMounted = false; // 清理时标记为未挂载
    };
  }, [avatarId]);

  return (
    <div
      ref={containerRef}
      className={`${styles.container} ${isFullScreen ? styles.fullScreen : ""}`}
    >
      <div className={styles.canvasContainer}>
        <div className={styles.canvas}>
          <VRMCanvas debug={false} modelUrl={modelUrl} modelType={modelType} />
        </div>
      </div>
      <div className={styles.fullScreenController}>
        {isFullScreen && <FullScreenController setTo={false} />}
      </div>
    </div>
  );
}
