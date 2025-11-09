"use client"; // 确保这是一个客户端组件

import { signIn, signOut } from "next-auth/react"; // 使用 NextAuth 的 signIn 进行登录
import { useRouter } from "next/navigation"; // 引入 useRouter 进行跳转
import { CSSProperties, useCallback, useState } from "react";
import { MdIcon, MdOutlinedTextField } from "react-material-web";
import ReactTypingEffect from "react-typing-effect";
import LoginButton from "../ui/widget/login/LoginButton"; // 保留 LoginButton 组件
import RegisterButton from "../ui/widget/login/RegisterButton"; // 保留 RegisterButton 组件
import SwitchButton from "../ui/widget/login/SwitchButton";
import styles from "./login.module.css";
import {
  getTypeWriterData,
  getTypeWriterHighLightChars,
} from "../lib/server/ui-polyfill/polyfill-data";
import TypeWriter from "../ui/widget/login/typeWriter";

export default function Page() {
  const [isRegistering, setIsRegistering] = useState<boolean>(false); // 用于切换登录和注册状态
  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [username, setUsername] = useState<string>(""); // 仅注册时使用
  const [confirmPassword, setConfirmPassword] = useState<string>(""); // 仅注册时使用
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null); // 注册成功信息

  const router = useRouter(); // 初始化 useRouter

  const typeWriterChars = getTypeWriterHighLightChars();
  const typeWriterTexts = getTypeWriterData();

  // 登录逻辑
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const result = await signIn("credentials", {
      redirect: false,
      email,
      password,
    });

    if (!result) {
      setError("登录失败，请重试");
      return;
    }

    if (result.error) {
      setError("邮箱或密码错误，请重试");
    } else if (result.ok && result.status === 200) {
      // 登录成功，等待一下让 cookie 设置完成，然后跳转
      setSuccess("登录成功，跳转中...");
      // 使用 window.location.href 强制刷新页面，确保 cookie 被读取
      setTimeout(() => {
        window.location.href = "/dashboard";
      }, 100);
    } else {
      setError("未知错误，请重试");
    }
  };

  // 注册逻辑
  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();

    if (password !== confirmPassword) {
      setError("两次输入的密码不匹配");
      return;
    }

    // 注册逻辑
    try {
      const res = await fetch("/api/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email,
          username,
          password,
        }),
      });

      const data = await res.json();

      if (res.ok) {
        setSuccess("注册成功，请登录！");
        setEmail("");
        setUsername("");
        setPassword("");
        setConfirmPassword("");
      } else {
        setError(data.message || "注册失败，请重试");
      }
    } catch (err) {
      setError("发生错误，请稍后重试");
    }
  };

  const handleLogOut = useCallback(() => {
    signOut();
  }, []);

  return (
    <div className={styles.background}>
      <img src={"/bkg-2.jpg"} alt=""></img>
      <div className={styles.overlay}></div>
      <div className={styles.login}>
        <div className={styles["welcome-back"]}>
          <h2>{isRegistering ? "注册新账号" : "欢迎回来"}</h2>
          <button onClick={handleLogOut}>登出</button>
          <h3>{isRegistering ? "请填写注册信息" : "请登录后继续"}</h3>
        </div>

        <form
          onSubmit={isRegistering ? handleRegister : handleLogin}
          className={styles.form}
        >
          <div className={styles["login-cridentials"]}>
            {isRegistering && (
              <MdOutlinedTextField
                className={styles.username}
                type="text"
                placeholder="用户名"
                value={username}
                onChange={(e) =>
                  setUsername((e.target as HTMLInputElement).value)
                }
                required
              />
            )}

            <MdOutlinedTextField
              className={styles.email}
              type="email"
              placeholder="邮箱"
              value={email}
              onChange={(e) => setEmail((e.target as HTMLInputElement).value)}
              required
            />

            <MdOutlinedTextField
              className={styles.password}
              type="password"
              placeholder="密码"
              value={password}
              onChange={(e) =>
                setPassword((e.target as HTMLInputElement).value)
              }
              required
            />

            {isRegistering && (
              <MdOutlinedTextField
                className={styles.confirmPassword}
                type="password"
                placeholder="确认密码"
                value={confirmPassword}
                onChange={(e) =>
                  setConfirmPassword((e.target as HTMLInputElement).value)
                }
                required
              />
            )}
          </div>

          {/* 在登录状态下显示的 LoginButton */}
          {!isRegistering && <LoginButton />}

          {/* 在注册状态下显示的 RegisterButton */}
          {isRegistering && <RegisterButton />}
        </form>

        <SwitchButton
          setIsRegistering={setIsRegistering}
          isRegistering={isRegistering}
        />

        {error && <p style={{ color: "red" }}>{error}</p>}
        {success && <p style={{ color: "green" }}>{success}</p>}
      </div>

      <div className={styles["left-guide"]}>
        <div className={styles.logo}>
          <h1>Logo</h1>
        </div>
        <TypeWriter
          typeWriterTexts={typeWriterTexts}
          typeWriterChars={typeWriterChars}
        />
        {/*
        <h2 className={styles.welcome}>
          现在开始体验 <br />
          实时交互
          <br />
          数字人
        </h2>
        */}
        <div className={styles["know-us"]}>
          <a href="" style={{ textDecoration: "underline" }}>
            了解我们 &gt;
          </a>
        </div>
      </div>

      <div className={styles["function-bar"]}>
        <div
          className={styles["card-variant1"]}
          style={{ gridRow: 1, gridColumn: 1 }}
        >
          <MdIcon>account_box</MdIcon>
          实时形象
        </div>
        <div
          className={styles["card-unused-1"]}
          style={{ gridRow: 1, gridColumn: 2 }}
        ></div>
        <div></div>
        <div
          className={styles["card-variant2"]}
          style={{ gridRow: 2, gridColumn: 1 }}
        >
          <MdIcon>palette</MdIcon>
          全能艺术家
        </div>
        <div
          className={styles["card-variant1"]}
          style={{ gridRow: 2, gridColumn: 2 }}
        >
          <MdIcon>construction</MdIcon>
          自定义形象
        </div>
        <div
          className={styles["card-unused-2"]}
          style={{ gridRow: 3, gridColumn: 1 }}
        ></div>
        <div
          className={styles["card-variant2"]}
          style={{ gridRow: 3, gridColumn: 2 }}
        >
          <MdIcon>school</MdIcon>
          知识问答
        </div>
      </div>
    </div>
  );
}
