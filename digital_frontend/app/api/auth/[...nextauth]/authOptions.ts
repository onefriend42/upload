import CredentialsProvider from "next-auth/providers/credentials";
import bcrypt from "bcrypt";
import { connectToDatabase } from "@/app/lib/server/core/db";
import { User } from "next-auth";

// 定义数据库中用户的数据类型
interface UserInDB {
  username: string;
  email: string;
  password: string; // 哈希值
}

export const authOptions = {
  providers: [
    CredentialsProvider({
      name: "Credentials",
      credentials: {
        email: { label: "Email", type: "email" },
        password: { label: "Password", type: "password" },
      },
      async authorize(credentials) {
        if (!credentials) {
          throw new Error("没有提供登录信息");
        }

        const { email, password } = credentials;

        // 连接数据库
        const connection = await connectToDatabase();

        // 查询用户信息，解构查询结果
        const [rows]: any = await connection.execute(
          `SELECT * FROM users WHERE email = ?`,
          [email]
        );

        // 如果没有找到用户
        if (!Array.isArray(rows) || rows.length === 0) {
          throw new Error("没有找到该用户");
        }

        const user: UserInDB = rows[0]; // rows[0] 是一个 UserInDB 类型的对象

        // 验证密码（将用户输入的明文密码与存储的哈希密码进行比较）
        const isPasswordValid = await bcrypt.compare(password, user.password);

        if (!isPasswordValid) {
          throw new Error("密码错误");
        }

        // 返回符合 NextAuth.js 期望的用户对象，添加 id 字段
        //把邮箱存起来，把id搞出去。
        const result: User = {
          id: email, // 将用户 email 用作 id，确保 id 字段存在
          name: user.username,
          email: user.email,
        };

        return result; // 返回符合 User 类型的对象，成功登录
      },
    }),
  ],
  pages: {
    signIn: "/login", // 登录页面路径
  },
  session: {
    strategy: "jwt" as const, // 使用 JWT 策略
    maxAge: 30 * 24 * 60 * 60, // 30 天
  },
  callbacks: {
    async jwt({ token, user }: any) {
      // 首次登录时，将用户信息添加到 token
      if (user) {
        token.id = user.id;
        token.email = user.email;
        token.name = user.name;
      }
      return token;
    },
    async session({ session, token }: any) {
      // 将 token 信息添加到 session
      if (token) {
        session.user.id = token.id;
        session.user.email = token.email;
        session.user.name = token.name;
      }
      return session;
    },
  },
  secret: process.env.NEXTAUTH_SECRET as string,
};
