import { MdIcon } from "react-material-web";
import styles from "./guideItem.module.css";

export default function GuideItem({
  title,
  content,
}: {
  title: React.ReactNode;
  content: string;
}) {
  return (
    <div>
      {title}
      <div className={styles.content}>
        <MdIcon>arrow_forward</MdIcon>
        <span className={styles.text}>{content}</span>
      </div>
    </div>
  );
}
