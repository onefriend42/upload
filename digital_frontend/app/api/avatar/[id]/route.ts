import { NextRequest, NextResponse } from 'next/server';
import mysql from 'mysql2/promise';

export async function GET(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    const avatarId = params.id;
    
    if (!avatarId) {
      return NextResponse.json(
        { error: 'Avatar ID is required' },
        { status: 400 }
      );
    }
    
    // 创建数据库连接
    const connection = await mysql.createConnection({
      host: process.env.MYSQL_HOST,
      port: Number(process.env.MYSQL_PORT),
      user: process.env.MYSQL_USER,
      password: process.env.MYSQL_PASSWORD,
      database: process.env.MYSQL_DATABASE,
    });
    
    try {
      // 查询角色信息（包含模型路径和类型）
      const [rows] = await connection.execute(
        'SELECT avatar_id, avatar_name, voice_id, fbx_model_path, model_type, avatar_model_id FROM avatars WHERE avatar_id = ?',
        [avatarId]
      );
      
      const avatars = rows as any[];
      
      if (avatars.length === 0) {
        return NextResponse.json(
          { error: 'Avatar not found' },
          { status: 404 }
        );
      }
      
      return NextResponse.json(avatars[0]);
      
    } finally {
      await connection.end();
    }
    
  } catch (error) {
    console.error('Error fetching avatar:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}

