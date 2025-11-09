"use client";

import { useEffect } from "react";
import { initColor, initTheme } from "./lib/client/theme";

//Hack - 一种非常奇怪的主题引入方式

export default function ThemeIniter() {
  useEffect(() => {
    initColor();
    initTheme();
  }, []);

  return <></>;
}
