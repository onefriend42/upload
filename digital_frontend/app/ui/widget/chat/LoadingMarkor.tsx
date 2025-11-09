import { MdLinearProgress } from "react-material-web";

export default function LoadingMarkor() {
  return (
    <div>
      <MdLinearProgress
        value={0.5}
        buffer={0.8}
        style={{ width: "16px" }}
      ></MdLinearProgress>
    </div>
  );
}
