import localFont from "next/font/local";

//全局字体
export const sarasaMono = localFont({
  src: [
    {
      path: "./SarasaMonoSC-Regular.ttf",
      weight: "400",
      style: "normal",
    },
    {
      path: "./SarasaMonoSC-Light.ttf",
      weight: "300",
      style: "normal",
    },
    {
      path: "./SarasaMonoSC-Bold.ttf",
      weight: "700",
      style: "normal",
    },
  ],
  variable: "--font-sarasaMono",
});
