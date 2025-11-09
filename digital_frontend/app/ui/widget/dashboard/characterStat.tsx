import { recent_character_stats } from "@/app/lib/server/seeding-data/placeholder-data";
import { MdElevatedCard } from "react-material-web";
import styles from "./characterStat.module.css";

export default function CharacterStat() {
  return (
    <div className={styles.container}>
      {Object.entries(recent_character_stats).map(([key, value], index) => (
        <MdElevatedCard
          key={key + value}
          className={[styles["card" + index], styles.card].join(" ")}
        >
          <h3>{key}</h3>
          <span>{value}</span>
        </MdElevatedCard>
      ))}
    </div>
  );
}
