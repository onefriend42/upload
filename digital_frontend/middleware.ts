import { NextResponse } from "next/server";
import { getToken } from "next-auth/jwt";
import type { NextRequest } from "next/server";

// 用于获取 JWT 的密钥
const secret = process.env.NEXTAUTH_SECRET;

export async function middleware(req: NextRequest) {
  const pathname = req.nextUrl.pathname;
  
  // 允许访问登录页面和 API 路由
  if (pathname === "/login" || pathname.startsWith("/api/")) {
    return NextResponse.next();
  }

  // 获取 token
  const token = await getToken({ req, secret });

  console.log(`token:${token ? "存在" : "null"}`);
  console.log(`pathname:${pathname}`);

  // 如果没有 token 并且不是访问登录页面，则重定向到登录页面
  if (!token) {
    console.log("重定向到登录页 - token 不存在");
    const loginUrl = new URL("/login", req.url);
    return NextResponse.redirect(loginUrl);
  }
  
  console.log("Token 验证通过，允许访问");
  // 允许已登录用户访问
  return NextResponse.next();
}

// 匹配所有路径，除了 /login 和静态资源
export const config = {
  matcher: ["/", "/dashboard/:path*"], // 只保护首页和 dashboard，登录页面不受保护
};

/*
import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export async function middleware(req: NextRequest) {
  // 如果请求不是登录页面，则重定向到登录页面
  if (req.nextUrl.pathname !== "/login-page") {
    return NextResponse.redirect(new URL("/login-page", req.url));
  }

  // 登录页面则允许继续访问
  return NextResponse.next();
}

// 匹配所有路径，除了 /login-page
export const config = {
  matcher: ["/((?!login-page).*)"], // 匹配所有路径，除了 /login-page
};*/
