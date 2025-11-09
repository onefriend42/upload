import { NextResponse } from 'next/server';
import { writeFile, mkdir } from 'fs/promises';
import path from 'path';
import fs from 'fs';

export async function POST(request: Request) {
  try {
    const formData = await request.formData();
    const file = formData.get('file') as File;
    
    if (!file) {
      return NextResponse.json(
        { error: '没有找到文件' },
        { status: 400 }
      );
    }

    // 将文件内容转换为 Buffer
    const bytes = await file.arrayBuffer();
    const buffer = Buffer.from(bytes);

    // 创建保存文件的目录路径
    const uploadDir = path.join(process.cwd(), 'public', 'uploads');
    
    // 确保目录存在
    if (!fs.existsSync(uploadDir)) {
      await mkdir(uploadDir, { recursive: true });
    }

    // 保存文件
    const filePath = path.join(uploadDir, file.name);
    await writeFile(filePath, buffer);
    
    // 返回文件的绝对路径
    return NextResponse.json({ 
      message: '文件上传成功',
      filePath: filePath.replace(/\\/g, '/') // 确保使用正斜杠
    });
    
  } catch (error) {
    console.error('文件上传错误:', error);
    return NextResponse.json(
      { error: '文件上传失败' },
      { status: 500 }
    );
  }
} 