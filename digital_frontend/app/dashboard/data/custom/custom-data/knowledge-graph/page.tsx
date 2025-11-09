import styles from "./knowledge-graph.module.css";
import KnowledgeGraphForm from "@/app/ui/widget/data/knowledge-graph/knowledgeGraphForm";

export default function Page() {
  return (
    <div className={styles.content}>
      <KnowledgeGraphForm />
    </div>
  );
}
