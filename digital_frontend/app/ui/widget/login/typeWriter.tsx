import { CSSProperties } from "react";
import ReactTypingEffect from "react-typing-effect";
import styles from "./typeWriter.module.css";

export default function TypeWriter({
  typeWriterTexts,
  typeWriterChars,
}: {
  typeWriterTexts: string[];
  typeWriterChars: string[];
}) {
  return (
    <ReactTypingEffect
      speed={200}
      eraseSpeed={100}
      typingDelay={1000}
      text={typeWriterTexts}
      cursorClassName={styles.cursor}
      displayTextRenderer={(text: string, i: any) => {
        return (
          <h2 className={styles.welcome}>
            {text.split("").map((char, i) => {
              const key = `${i}`;
              const styles: CSSProperties = {};
              if (i % 2 === 0) {
                styles.color = "var(--md-sys-color-primary)";
              }
              if (typeWriterChars.includes(char)) {
                styles.background = "linear-gradient(to top, red, yellow)";
                styles.backgroundClip = "text";
                styles.color = "transparent";
                styles.borderBottom =
                  "2px solid linear-gradient(to top, red, yellow)";
              }
              return (
                <span key={key} style={styles}>
                  {char}
                </span>
              );
            })}
          </h2>
        );
      }}
    />
  );
}
