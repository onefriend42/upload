import { NextRequest, NextResponse } from "next/server";
import bcrypt from "bcrypt";
import { connectToDatabase } from "@/app/lib/server/core/db"; // 确保路径正确

export async function POST(req: NextRequest) {
  const { email, username, password } = await req.json();

  if (!email || !password || !username) {
    return NextResponse.json(
      { message: "请提供完整的注册信息" },
      { status: 400 }
    );
  }

  const connection = await connectToDatabase();

  try {
    const [existingUsers]: any = await connection.execute(
      `SELECT * FROM users WHERE email = ?`,
      [email]
    );

    if (existingUsers.length > 0) {
      return NextResponse.json({ message: "该邮箱已被注册" }, { status: 400 });
    }

    const hashedPassword = await bcrypt.hash(password, 10);

    const [result]: any = await connection.execute(
      `INSERT INTO users (username, email, password) VALUES (?, ?, ?)`,
      [username, email, hashedPassword]
    );

    if (result.affectedRows === 1) {
      return NextResponse.json({ message: "注册成功" }, { status: 201 });
    } else {
      throw new Error("用户注册失败");
    }
  } catch (error) {
    return NextResponse.json({ message: "服务器错误" }, { status: 500 });
  }
}
