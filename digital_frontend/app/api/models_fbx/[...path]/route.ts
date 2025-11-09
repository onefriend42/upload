import { NextRequest, NextResponse } from 'next/server';
import { readFile } from 'fs/promises';
import { join } from 'path';
import { existsSync, readdirSync } from 'fs';

export async function GET(
  request: NextRequest,
  { params }: { params: { path: string[] } }
) {
  try {
    // 构建文件路径
    const modelsDir = join(process.cwd(), 'public', 'models_fbx');
    const filePath = join(modelsDir, ...params.path);
    
    // 检查文件是否存在
    if (existsSync(filePath)) {
      // 文件存在，直接返回
      const fileBuffer = await readFile(filePath);
      const fileName = params.path[params.path.length - 1];
      const ext = fileName.split('.').pop()?.toLowerCase();
      const contentType = ext === 'png' ? 'image/png' : 
                         ext === 'jpg' || ext === 'jpeg' ? 'image/jpeg' : 
                         ext === 'fbx' ? 'application/octet-stream' :
                         'application/octet-stream';
      
      return new NextResponse(fileBuffer, {
        headers: {
          'Content-Type': contentType,
          'Cache-Control': 'public, max-age=31536000, immutable',
        },
      });
    }
    
    // 如果直接路径不存在，尝试查找匹配的文件夹
    // 例如：如果请求 input_xxx_textured.fbm/xxx.png
    // 但实际文件夹是 MEN-xxx_20251109_082136_textured.fbm
    if (params.path.length >= 2) {
      const requestedFolder = params.path[0];
      const fileName = params.path.slice(1).join('/');
      
      // 查找所有 .fbm 文件夹
      const folders = readdirSync(modelsDir, { withFileTypes: true });
      
      for (const folder of folders) {
        if (folder.isDirectory() && folder.name.endsWith('.fbm')) {
          // 检查文件夹中是否有请求的文件
          const texturePath = join(modelsDir, folder.name, fileName);
          if (existsSync(texturePath)) {
            const fileBuffer = await readFile(texturePath);
            const ext = fileName.split('.').pop()?.toLowerCase();
            const contentType = ext === 'png' ? 'image/png' : 
                               ext === 'jpg' || ext === 'jpeg' ? 'image/jpeg' : 
                               'application/octet-stream';
            
            return new NextResponse(fileBuffer, {
              headers: {
                'Content-Type': contentType,
                'Cache-Control': 'public, max-age=31536000, immutable',
              },
            });
          }
        }
      }
    }
    
    // 文件未找到
    console.warn(`⚠️ 纹理文件未找到: ${params.path.join('/')}`);
    return NextResponse.json(
      { error: 'File not found', path: params.path.join('/') },
      { status: 404 }
    );
    
  } catch (error) {
    console.error('❌ 提供模型文件时出错:', error);
    return NextResponse.json(
      { error: 'Internal server error', details: error instanceof Error ? error.message : String(error) },
      { status: 500 }
    );
  }
}

