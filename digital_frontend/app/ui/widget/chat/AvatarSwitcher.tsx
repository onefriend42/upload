"use client"; // 标记该组件为客户端组件，允许使用 React hooks

import { avatarCharacter1 } from "@/app/lib/server/seeding-data/placeholder-data";
import { user_avatars } from "@/app/lib/server/seeding-data/seeding-data";
import Image from "next/image";
import { useEffect, useState } from "react";
import { MdFilledIconButton, MdIcon, MdRipple } from "react-material-web";
import styles from "./AvatarSwitcher.module.css";

export default function AvatarSwitcher({
  params,
}: {
  params: { id?: string }[];
}) {
  // 定义状态，用于管理当前选中的头像 ID 和展开按钮的显示状态
  const [selectedAvatarId, setSelectedAvatarId] = useState<string | null>(null);
  const [showExpandButton, setShowExpandButton] = useState(false);
  const [showAllAvatars, setShowAllAvatars] = useState(false);
  const [avatars, setAvatars] = useState(user_avatars);

  // 选择头像时，将选中的头像放到最前面
  const handleAvatarClick = (avatar_id: string) => {
    setSelectedAvatarId(avatar_id);
    setAvatars((prevAvatars) => {
      const selectedAvatar = prevAvatars.find(
        (avatar) => avatar.avatar_id === avatar_id
      );
      const remainingAvatars = prevAvatars.filter(
        (avatar) => avatar.avatar_id !== avatar_id
      );
      return selectedAvatar
        ? [selectedAvatar, ...remainingAvatars]
        : prevAvatars;
    });
  };

  // 当组件加载时，从路径参数中获取当前选中的角色 ID
  useEffect(() => {
    if (params && params.length > 0) {
      setSelectedAvatarId(params[0].id || null); // 设置选中的头像 ID，默认取第一个用户的 ID
    }
  }, [params]);

  // 检查头像列表是否需要显示展开按钮
  useEffect(() => {
    const checkExpandButtonVisibility = () => {
      setShowExpandButton(avatars.length > 3); // 当用户头像数量大于 3 时显示展开按钮
    };

    checkExpandButtonVisibility(); // 初始化检查

    // 监听窗口大小变化，动态更新展开按钮的显示状态
    window.addEventListener("resize", checkExpandButtonVisibility);
    return () => {
      window.removeEventListener("resize", checkExpandButtonVisibility); // 清理监听器
    };
  }, [avatars]); // 依赖于用户头像数组
  return (
    <div className={styles["switch-avatar-container"]}>
      {/* 渲染用户头像列表，最多显示三个头像，除非展开按钮被点击 */}
      {avatars.slice(0, showAllAvatars ? avatars.length : 3).map((avatar) => {
        return (
          <div
            className={`${styles["avatar-badge"]} ${
              avatar.avatar_id === selectedAvatarId
                ? styles["selected"] // 如果头像被选中，添加选中样式
                : ""
            }`}
            key={avatar.avatar_id} // 唯一键
            onClick={() => handleAvatarClick(avatar.avatar_id)} // 点击头像时更新选中状态并移动到最前面
            style={{
              backgroundColor:
                avatar.avatar_id === selectedAvatarId
                  ? "var(--container-highlight-background-color, '#fff')"
                  : "transparent", // 高亮选中头像的背景
            }}
          >
            <Image
              src={avatarCharacter1} // 默认头像图像
              alt="an avatar"
              className={styles["avatar-image"]}
            />
            {avatar.avatar_id === selectedAvatarId && (
              <Image
                src="/check_circle.svg" // 显示选中标记
                alt="√"
                width={16}
                height={16}
                className={styles.checkmark}
              ></Image>
            )}
            <MdRipple></MdRipple> {/* 点击波纹效果 */}
          </div>
        );
      })}
      {/* 只有当头像数量大于 3 时才显示展开按钮 */}
      {showExpandButton && !showAllAvatars && (
        <MdFilledIconButton onClick={() => setShowAllAvatars(true)}>
          <MdIcon>more_horiz</MdIcon> {/* 展开按钮图标 */}
        </MdFilledIconButton>
      )}
      {showAllAvatars && (
        <MdFilledIconButton onClick={() => setShowAllAvatars(false)}>
          <MdIcon>less_horiz</MdIcon> {/* 收起按钮图标 */}
        </MdFilledIconButton>
      )}
    </div>
  );
}
