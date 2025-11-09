import type { Metadata } from "next";
import "./app.css";
import "./variables.css";
import "./client/fonts/font.css";
import { sarasaMono } from "./client/fonts/font";
import ThemeIniter from "./themeIniter";
export const metadata: Metadata = {
  title: "Digihuman - 数字人项目",
  description: "数字人项目, 用于测试实时可交互、可自定义形象的虚拟角色",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <ThemeIniter></ThemeIniter>
      <body className={sarasaMono.variable}>{children}</body>
    </html>
  );
}
