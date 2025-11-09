# SMPLitex Flask 服务使用说明

## 服务概述

SMPLitex Flask 服务提供图片上传和FBX模型生成功能，运行在端口 **5555**。

## 启动服务

```bash
cd /root/sj-tmp/SMPLitex
python smplitex_server.py
```

或者使用启动脚本：

```bash
bash start_smplitex_server.sh
```

服务启动后，访问 `http://localhost:5555` 查看服务状态。

## API 接口

### 1. 健康检查

```
GET http://localhost:5555/health
```

### 2. 生成FBX模型（主要接口）

```
POST http://localhost:5555/generate_avatar_from_image
Content-Type: multipart/form-data

参数:
- file: 图片文件 (必需，支持 .png, .jpg, .jpeg)
- char_uid: 角色ID (可选)
```

**响应示例：**
```json
{
  "status": "SUCCESS",
  "msg": "请求成功",
  "fbx_model": "/models_fbx/person_20251109_123456_textured.fbx",
  "texture_folder": "/models_fbx/person_20251109_123456_textured.fbm",
  "char_uid": "xxx",
  "timestamp": "20251109_123456"
}
```

### 3. 访问模型文件

```
GET http://localhost:5555/api/models/<filename>
GET http://localhost:5555/api/models/<folder>/<filename>
```

## 文件保存位置

- **上传的图片**: `SMPLitex/uploads/`
- **生成的FBX模型**: `digital_frontend/public/models_fbx/`
- **工作空间**: `SMPLitex/output/workspace_<timestamp>/`

## 前端集成示例

```typescript
// 上传图片并生成FBX模型
const formData = new FormData();
formData.append('file', imageFile);
formData.append('char_uid', characterId); // 可选

const response = await fetch('http://localhost:5555/generate_avatar_from_image', {
  method: 'POST',
  body: formData
});

const data = await response.json();
if (data.status === 'SUCCESS') {
  console.log('FBX模型路径:', data.fbx_model);
  // 使用 data.fbx_model 加载模型
}
```

## 注意事项

1. 确保 Blender 已安装并在 PATH 中
2. 确保 FBX 白模文件存在于 `SMPLitex/model/T-Pose_skin.fbx`
3. 生成过程可能需要几分钟，请耐心等待
4. 生成的FBX文件会自动保存到前端public目录，可直接在前端使用

