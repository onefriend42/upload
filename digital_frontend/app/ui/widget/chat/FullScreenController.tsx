"use client";

import { useRouter } from "next/navigation";
import { MdIcon, MdIconButton } from "react-material-web";

export default function FullScreenController({ setTo }: { setTo: boolean }) {
  const router = useRouter();

  const setFullScreenState = () => {
    router.push(`/dashboard/scene/chat?isFullScreen=${setTo}`);
  };

  return (
    <MdIconButton
      onClick={() => {
        setFullScreenState();
      }}
    >
      <MdIcon>center_focus_strong</MdIcon> {/* 相机聚焦按钮 */}
    </MdIconButton>
  );
}
