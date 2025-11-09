# API 代理配置说明

## 📋 概述

本项目已配置 Next.js API 代理，实现通过单一端口（8080）访问所有后端服务。

## 🔧 配置内容

### 1. 代理的服务端口

| 服务名称 | 内部端口 | 代理路径 | 说明 |
|---------|---------|---------|------|
| 主后端服务 (Flask) | 5000 | `/api/backend/*` | 聊天、语音合成、流式响应等 |
| 知识图谱服务 (LightRAG) | 11111 | `/api/knowledge/*` | 知识查询、图谱可视化、实体管理 |
| 情感分析服务 (VrmEmotionSystem) | 4000 | `/api/emotion/*` | 文本情感分析、VRM表情参数生成 |
| TTS 语音服务 | 5002 | `/api/tts/*` | 文字转语音 |

### 2. 修改的文件

- ✅ `/next.config.mjs` - 添加了 `rewrites` 配置
- ✅ `/app/lib/config/api.ts` - 更改为代理路径

## 🚀 部署步骤

### 前提条件

确保所有后端服务在服务器上正常运行：
- Flask 主服务运行在 5000 端口
- LightRAG 服务运行在 11111 端口
- 情感分析服务运行在 4000 端口
- TTS 服务运行在 5002 端口（如果使用）

### 部署前端

1. **重启前端服务**（必须）：
   ```bash
   cd /root/sj-tmp/digital_frontend
   
   # 停止当前运行的服务（如果有）
   # Ctrl + C 或 kill 相应进程
   
   # 重新启动
   npm run dev
   # 或者如果使用 pnpm
   pnpm dev
   ```

2. **验证服务启动**：
   - 前端应该在 8080 端口启动
   - 外部访问地址：`http://xn-b.suanjiayun.com:61289`

## 🔍 工作原理

```
浏览器（本地）
    ↓
http://xn-b.suanjiayun.com:61289/api/knowledge/query
    ↓
Next.js 前端服务器（8080端口）
    ↓ [内部转发]
localhost:11111/query （服务器内部通信）
    ↓
返回响应给浏览器
```

**关键点：**
- 浏览器的请求发送到 `http://xn-b.suanjiayun.com:61289`
- Next.js 接收到 `/api/knowledge/*` 请求后，内部转发到 `http://localhost:11111/*`
- 所有通信都在服务器内部完成，不需要额外的外部端口
- 浏览器认为所有请求都是同源的，**不会触发 CORS 跨域问题**

## ✅ 测试方法

1. **打开浏览器控制台**（F12）

2. **访问你的应用**：`http://xn-b.suanjiayun.com:61289`

3. **查看网络请求**：
   - 打开 Network/网络 标签
   - 进行聊天、知识查询等操作
   - 检查请求 URL 是否是 `/api/backend/*`、`/api/knowledge/*` 等

4. **验证功能**：
   - ✅ 聊天功能
   - ✅ 流式语音合成
   - ✅ 知识图谱查询
   - ✅ 情感分析/表情生成
   - ✅ 实体添加/删除

## 🐛 故障排查

### 问题 1：请求返回 404

**可能原因：**
- Next.js 服务未重启
- 代理配置路径不匹配

**解决方法：**
```bash
# 重启前端服务
cd /root/sj-tmp/digital_frontend
npm run dev
```

### 问题 2：请求超时或连接失败

**可能原因：**
- 后端服务未启动
- 端口号配置错误

**解决方法：**
```bash
# 检查各服务是否运行
netstat -tulpn | grep 5000   # Flask 主服务
netstat -tulpn | grep 11111  # LightRAG 知识图谱
netstat -tulpn | grep 4000   # 情感分析服务
```

### 问题 3：CORS 错误（理论上不应出现）

**说明：**
使用代理后，浏览器认为所有请求都是同源的，不应该出现 CORS 错误。

如果仍然出现：
- 检查是否有代码直接使用了绝对 URL（如 `http://localhost:5000`）
- 确保所有请求都通过 `getApiUrl()` 函数生成

## 📝 环境变量（可选）

如果需要覆盖默认配置，可以创建 `.env.local` 文件：

```bash
# 仅在需要自定义配置时使用
NEXT_PUBLIC_API_URL=/api/backend
NEXT_PUBLIC_KNOWLEDGE_API_URL=/api/knowledge
NEXT_PUBLIC_EMOTION_API_URL=/api/emotion
NEXT_PUBLIC_TTS_API_URL=/api/tts
```

## 🎯 优势总结

✅ **单端口访问** - 只需开放 8080 端口（外部 61289）
✅ **无跨域问题** - 所有请求同源
✅ **安全性更高** - 后端服务不直接暴露到公网
✅ **便于管理** - 统一入口，易于监控和日志记录
✅ **支持流式响应** - Next.js rewrites 完全支持 SSE 和流式数据

## 📞 联系支持

如有问题，请检查：
1. 后端服务日志
2. Next.js 开发服务器日志
3. 浏览器控制台错误信息

