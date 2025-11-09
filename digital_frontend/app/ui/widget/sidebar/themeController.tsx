//客户端组件, 用于控制主题颜色
"use client";

import {
  MdOutlinedSegmentedButtonSet,
  MdOutlinedSegmentedButton,
  MdIcon,
  MdFilledIconButton,
  MdOutlinedButton,
  MdFilledButton,
} from "react-material-web";

import styles from "./themeController.module.css";
import {
  changeColor,
  changeTheme,
  ColorTheme,
  DEFAULT_COLOR,
} from "@/app/lib/client/theme";
import { useCallback, useEffect, useState } from "react";
import ReactModal from "react-modal";
import { HexColorPicker } from "react-colorful";
import { useDebouncedCallback } from "use-debounce";
import { AnimatePresence, motion } from "framer-motion";

//用于颜色选择器的模态框
const colorPickerCustomStyles = {
  overlay: {
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    zIndex: 100000000
  },
  content: {
    top: "50%",
    left: "50%",
    right: "auto",
    bottom: "auto",
    transform: "translate(-50%, -50%)",
    padding: "16px",
    backgroundColor: "transparent",
    border: "none",
    width: "fit-content",
    height: "fit-content",
    overflow: "hidden",
    zIndex: 100000001
  },
};

export default function ThemeController() {
  const [theme, setTheme] = useState<ColorTheme>();
  const [colorPickerVisible, setColorPickerVisible] = useState<boolean>();
  const [color, setColor] = useState<string>();
  const [tempColor, setTempColor] = useState<string>();

  useEffect(() => {
    const _theme = localStorage.getItem("theme");
    if (_theme) {
      setTheme(_theme as ColorTheme);
    } else {
      setTheme("system");
    }

    const _color = localStorage.getItem("sourceColor");
    if (_color) {
      setColor(_color);
    } else {
      setColor(DEFAULT_COLOR);
    }
  }, []);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      ReactModal.setAppElement('body');
    }
  }, []);

  const changeThemeInternal = useCallback((newTheme: ColorTheme) => {
    setTheme(newTheme);
    changeTheme(newTheme);
  }, []);

  const changeColorInternal = useDebouncedCallback((newColor: string) => {
    changeColor(newColor);
    setTempColor(newColor);
  }, 10);

  const applyColor = () => {
    closeColorPicker();
    if (tempColor) {
      setColor(tempColor);
      changeColor(tempColor);
    }
  };

  const discardColor = () => {
    closeColorPicker();
    if (color) {
      changeColor(color);
    }
  };

  const closeColorPicker = () => {
    setColorPickerVisible(false);
  };

  return (
    <>
      <MdOutlinedSegmentedButtonSet className={styles.mode}>
        <MdOutlinedSegmentedButton
          selected={theme === "light"}
          hasIcon
          noCheckmark
          onClick={() => changeThemeInternal("light")}
        >
          <MdIcon slot="icon">light_mode</MdIcon>
        </MdOutlinedSegmentedButton>
        <MdOutlinedSegmentedButton
          selected={theme === "system"}
          hasIcon
          noCheckmark
          onClick={() => changeThemeInternal("system")}
        >
          <MdIcon slot="icon">brightness_medium</MdIcon>
        </MdOutlinedSegmentedButton>
        <MdOutlinedSegmentedButton
          selected={theme === "dark"}
          hasIcon
          noCheckmark
          onClick={() => changeThemeInternal("dark")}
        >
          <MdIcon slot="icon">dark_mode</MdIcon>
        </MdOutlinedSegmentedButton>
      </MdOutlinedSegmentedButtonSet>
      <motion.div layoutId="color-picker">
        <MdFilledIconButton
          className={styles.pallete}
          onClick={() => {
            setColorPickerVisible(!colorPickerVisible);
          }}
        >
          <MdIcon>palette</MdIcon>
        </MdFilledIconButton>
      </motion.div>
      <AnimatePresence>
        {colorPickerVisible && (
          <div className={styles.modalOverlay} onClick={closeColorPicker}>
            <motion.div
              className={styles["color-picker"]}
              layoutId="color-picker"
              onClick={e => e.stopPropagation()}
            >
              <HexColorPicker onChange={changeColorInternal} />
              <div className={styles["color-picker-actions"]}>
                <MdOutlinedButton
                  className={styles["action-button"]}
                  onClick={discardColor}
                >
                  关闭
                  <MdIcon slot="icon">close</MdIcon>
                </MdOutlinedButton>
                <MdFilledButton
                  className={styles["action-button"]}
                  onClick={applyColor}
                >
                  应用
                  <MdIcon slot="icon">check</MdIcon>
                </MdFilledButton>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
}
