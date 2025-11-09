import AudioPlayer from "@/app/test-components/AudioPlayer";
import styles from "./test.module.css";
import RawPcmPlayer from "@/app/test-components/RawPCMPlayer";

export default function Page() {
  return (
    <div className={styles.content}>
      <h2>(开发人员用)新功能测试页面</h2>
      <div className={styles["test-audio-streaming-container"]}>
        <h3>流式音频传输</h3>
        <RawPcmPlayer />
      </div>
    </div>
  );
}
