/** @type {import('next').NextConfig} */

const nextConfig = {
  output: "standalone",
  reactStrictMode: true,
  devIndicators: {
    appIsrStatus: false,
  },
  //自动重定向
  async redirects() {
    return [
      {
        source: "/",
        destination: "/dashboard",
        permanent: true,
      },
    ];
  },
  
  // // API 代理配置 - 将所有后端请求通过前端端口转发
  // async rewrites() {
  //   return [
  //     // 主后端服务（Flask - 端口 5000）
  //     // 处理：聊天、语音合成、流式响应等
  //     {
  //       source: '/api/backend/:path*',
  //       destination: 'http://localhost:5000/:path*',
  //     },
  //     // 知识图谱服务（LightRAG - 端口 11111）
  //     // 处理：知识查询、图谱可视化、实体管理等
  //     {
  //       source: '/api/knowledge/:path*',
  //       destination: 'http://localhost:11111/:path*',
  //     },
  //     // 情感分析服务（VrmEmotionSystem - 端口 4000）
  //     // 处理：文本情感分析、VRM表情参数生成
  //     {
  //       source: '/api/emotion/:path*',
  //       destination: 'http://localhost:4000/:path*',
  //     },
  //     // TTS 语音服务（端口 5002）
  //     // 处理：文字转语音
  //     {
  //       source: '/api/tts/:path*',
  //       destination: 'http://localhost:5002/:path*',
  //     },
  //   ];
  // },
  
  // 解决 Docker 容器中文件监视器限制问题
  webpack: (config, { dev, isServer }) => {
    if (dev) {
      config.watchOptions = {
        poll: 1000, // 每秒检查一次文件变化
        aggregateTimeout: 300, // 延迟重新构建
        ignored: ['**/node_modules', '**/.next', '**/.git'], // 忽略不需要监视的目录
      };
    }
    return config;
  },
  // 额外的开发服务器配置
  ...(process.env.NODE_ENV === 'development' && {
    experimental: {
      // 禁用 Fast Refresh 的严格模式（可选）
      caseSensitiveRoutes: false,
    },
  }),
};

export default nextConfig;
