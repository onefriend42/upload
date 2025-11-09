"use client";
import { useActiveAvatarState } from "@/app/lib/client/states/states";
import {
  deleteSelectableAvatar,
  getSelectableAvatar,
} from "@/app/lib/server/actions/data-fetch";
import { SelectableAvatar } from "@/app/lib/server/types/definitions";
import { AnimatePresence, motion } from "framer-motion";
import { useRouter } from "next/navigation";
import { useCallback, useState, useEffect } from "react";
import toast from "react-hot-toast";
import {
  MdElevatedCard,
  MdFilledButton,
  MdIcon,
  MdOutlinedButton,
} from "react-material-web";
import ReactModal from "react-modal";
import styles from "./CreateRole.module.css";

export default function CreateRole({
  selectableAvatars,
  handleFullScreen,
  isFullScreen,
}: {
  selectableAvatars: SelectableAvatar[] | undefined;
  handleFullScreen: () => void;
  isFullScreen: boolean;
}) {
  useEffect(() => {
    if (typeof window !== 'undefined') {
      ReactModal.setAppElement('body');
    }
  }, []);

  if (!selectableAvatars) {
    selectableAvatars = [];
  }

  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [avatarToDelete, setAvatarToDelete] = useState<string | null>();

  const DeleteCustomStyles = {
    content: {
      top: "50%",
      left: "50%",
      right: "auto",
      bottom: "auto",
      transform: "translate(-50%, -50%)",
      padding: "16px",
      backgroundColor: "transparent",
      border: "none",
      width: "fit-content",
      height: "fit-content",
      overflow: "hidden",
      zIndex: "1000",
    },
  };
  //存储选中的角色 ID
  const [selectedRole, setSelectedRole] = useState<string | null>(null);
  //显示删除按钮
  const [isManageMode, setIsManageMode] = useState(false);
  const [setActiveAvatar] = useActiveAvatarState((state) => [
    state.setAvatarId,
  ]);

  //页面跳转
  const router = useRouter();

  // 处理角色选择，保存选中的角色 ID
  const handleRoleSelection = useCallback((roleId: string) => {
    setSelectedRole(roleId);
    setActiveAvatar(roleId);  // 更新 useActiveAvatarState
  }, [setActiveAvatar]);

  const openDeleteModal = (avatar_id: string) => {
    //deleteSelectableAvatar(avatar_id);
    setIsDeleteModalOpen(true);
    setAvatarToDelete(avatar_id);
  };

  // 确认选中的角色
  const handleConfirm = useCallback(() => {
    if (!selectedRole) {
      return;
    }
    setActiveAvatar(selectedRole);
  }, [selectedRole, router]);

  // 切换管理模式
  const toggleManageMode = useCallback(() => {
    setIsManageMode((prevMode) => !prevMode);
  }, []);

  // 处理删除角色
  const handleDeleteAvatar = useCallback(async (roleId: string) => {
    try {
      await deleteSelectableAvatar(roleId);

      toast.success((t) => <div className={styles.toast}>删除成功！</div>, {
        duration: 6000,
        style: {
          borderRadius: "24px",
          background: "var(--md-sys-color-tertiary-container, #333)",
          color: "var(--text-color)",
        },
      });
      console.log("角色已删除");
      // 更新角色列表
      await getSelectableAvatar();
    } catch (error) {
      console.error("删除角色失败", error);
      toast.error(
        (t) => <div className={styles.toast}>删除失败，请重试！</div>,
        {
          duration: 6000,
          style: {
            borderRadius: "24px",
            background: "var(--md-sys-color-error-container, #f44336)",
            color: "white",
          },
        }
      );
    }
  }, []);

  return (
    <>
      <div className={styles.fullscreenContainer}>
        <div className={styles["avatar-selector"]}>
          <div className={styles["selectors-header"]}>
            <h3>选择角色</h3>
            <div className={styles["a-s-actions-container"]}>
              {/* 自定义角色按钮 */}
              <MdFilledButton
                className={styles["action-buttons"]}
                onClick={() => router.push("/dashboard/data/custom/custom-character")}
              >
                <MdIcon slot="icon">build</MdIcon>
                自定义角色
              </MdFilledButton>
              {/* 管理角色按钮 */}
              <MdFilledButton
                className={styles["action-buttons"]}
                onClick={toggleManageMode}
              >
                <MdIcon slot="icon">manage_accounts</MdIcon>
                管理角色
              </MdFilledButton>
              {/* 全部显示按钮 */}
              <MdFilledButton
                className={styles["action-buttons"]}
                onClick={() => {
                  handleFullScreen();
                }}
              >
                <MdIcon slot="icon">
                  {isFullScreen ? "close_fullscreen" : "open_in_full"}
                </MdIcon>
                {isFullScreen ? "正常大小" : "全部显示"}
              </MdFilledButton>
            </div>
          </div>

          {/* 显示角色列表 */}
          <div className={styles["avatar-selector-content"]}>
            {selectableAvatars.map((avatar, index) => (
              <MdElevatedCard
                // 动态应用选中样式以区分被选中的角色卡片
                className={`${styles["group-card"]} ${
                  selectedRole === avatar.avatar_id
                    ? styles["selected-card"]
                    : ""
                }`}
                key={index}
                onClick={() => handleRoleSelection(avatar.avatar_id)} // 点击卡片选择角色
              >
                <div className={styles["a-s-content-wrapper"]}>
                  {isManageMode && (
                    <button
                      className={styles["delete-button"]}
                      onClick={(e) => {
                        e.stopPropagation(); // 阻止事件冒泡以防止触发选择角色
                        setAvatarToDelete(avatar.avatar_id);
                        openDeleteModal(avatar.avatar_id);
                        {
                          /*handleDeleteAvatar(avatar.avatar_id);*/
                        }
                      }}
                    >
                      <MdIcon>remove_circle</MdIcon>
                    </button>
                  )}

                  {/* 角色头像 
                  <Image
                    src={avatar.avatar_image_url}
                    alt="头像"
                    className={styles["avatar-img"]}
                  />
                  */}
                  {/* 角色信息，包括名称、上次聊天时间和描述 */}
                  <div className={styles["avatar-info-container"]}>
                    <strong>{avatar.avatar_name}</strong>
                    <span>
                      <strong>
                        {avatar.last_chat_time ? "上次聊天" : "还没有聊过天哦"}
                      </strong>
                      {avatar.last_chat_time?.toString()}
                    </span>
                    <p>{avatar.description}</p>
                  </div>
                  {/* 如果该角色被选中，显示绿色的勾选标记 */}
                  {selectedRole === avatar.avatar_id && (
                    <div className={styles["checkmark"]}>
                      <MdIcon>check_circle</MdIcon>
                    </div>
                  )}
                </div>
              </MdElevatedCard>
            ))}
          </div>
        </div>
      </div>
      <AnimatePresence mode="wait">
        {isDeleteModalOpen && (
          <motion.div>
            <div
              className={styles["delete-modal-overlay"]}
              onClick={() => setIsDeleteModalOpen(false)}
            >
              <motion.div
                className={styles["delete-confirm"]}
                initial={{ marginTop: "50vh" }}
                animate={{ marginTop: "0vh" }}
                onClick={e => e.stopPropagation()}
              >
                <h2>确认删除</h2>
                <p>您确定要删除这个角色吗？</p>
                <MdFilledButton
                  onClick={() => {
                    if (avatarToDelete) {
                      handleDeleteAvatar(avatarToDelete);
                      setAvatarToDelete(null);
                    }
                    setIsDeleteModalOpen(false);
                  }}
                  className={styles["delete-confirm-button"]}
                >
                  确认
                </MdFilledButton>
                <MdOutlinedButton
                  onClick={() => setIsDeleteModalOpen(false)}
                  className={styles["delete-confirm-button"]}
                >
                  取消
                </MdOutlinedButton>
              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
