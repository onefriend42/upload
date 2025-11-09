declare global {
  namespace NodeJS {
    interface ProcessEnv {
      // MySQL 数据库配置
      MYSQL_HOST: string; //MySQL连接主机
      MYSQL_PORT: number; //MySQL连接端口
      MYSQL_DATABASE: string; //MySQL数据库
      MYSQL_USER: string; //MySQL连接用户名
      MYSQL_PASSWORD: string; //MySQL连接密码
      
      // 后端 API 配置
      NEXT_PUBLIC_API_URL?: string; // 主后端 API 地址（Flask）
      NEXT_PUBLIC_TTS_API_URL?: string; // TTS 服务 API 地址
      NEXT_PUBLIC_KNOWLEDGE_API_URL?: string; // 知识图谱服务 API 地址
      NEXT_PUBLIC_EMOTION_API_URL?: string; // 情感分析服务 API 地址
      
      // NextAuth 配置
      NEXTAUTH_SECRET?: string; // NextAuth 密钥
    }
  }
}

export {};
