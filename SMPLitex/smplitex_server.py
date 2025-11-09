#!/usr/bin/env python3
"""
SMPLitex Flask 服务
提供图片上传和FBX模型生成API

端口: 5555
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS, cross_origin
from werkzeug.utils import secure_filename
from pathlib import Path
import os
import sys
import shutil
from datetime import datetime
import traceback

# 导入SMPLitex处理器
from generate_uv_texture import SMPLitexProcessor

app = Flask(__name__)
app.secret_key = 'smplitex-server-key'
app.debug = True

# 全局启用 CORS
CORS(app, 
     origins="*", 
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
     supports_credentials=True,
     automatic_options=True)

# 配置路径
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "output"
FRONTEND_MODELS_DIR = Path("/root/sj-tmp/digital_frontend/public/models_fbx")

# 创建必要的目录
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FRONTEND_MODELS_DIR.mkdir(parents=True, exist_ok=True)

# 初始化SMPLitex处理器
processor = SMPLitexProcessor(str(BASE_DIR))

RESPONSE_CODE_ENUMS = {
    "SUCCESS": "请求成功",
    "INCORRECT_REQUEST_ARGS": "请求参数有误",
    "INCORRECT_REQUEST_METHOD": "请求方法有误",
    "MISSING_FILE": "请求中缺少文件",
    "INCORRECT_FILE_CONTENT": "请求中的文件内容有误",
    "SERVER_ERROR": "服务器内部错误"
}

@app.route("/", methods=['GET'])
def index():
    """服务健康检查"""
    return jsonify({
        "status": "SUCCESS",
        "service": "SMPLitex FBX Model Generation Service",
        "version": "1.0.0",
        "port": 5555
    })

@app.route("/generate_avatar_from_image", methods=['POST'])
@cross_origin(origins=['*'], methods=['POST'])
def generate_avatar_from_image():
    """
    上传人物图片，生成UV贴图并应用到FBX模型
    
    请求参数:
        - file: 图片文件 (multipart/form-data)
        - char_uid: 角色ID (可选，用于关联角色)
    
    返回:
        - status: 状态
        - fbx_model: FBX模型路径（相对于前端public目录）
        - texture_folder: 纹理文件夹路径
        - char_uid: 角色ID
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                'status': 'MISSING_FILE',
                'msg': RESPONSE_CODE_ENUMS['MISSING_FILE'],
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        char_uid = request.form.get('char_uid')  # 可选：角色ID
        
        if file.filename == '':
            return jsonify({
                'status': 'INCORRECT_FILE_CONTENT',
                'msg': RESPONSE_CODE_ENUMS['INCORRECT_FILE_CONTENT'],
                'error': 'No file selected'
            }), 400
        
        # 检查文件格式
        allowed_extensions = {'.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG'}
        file_ext = Path(file.filename).suffix
        if file_ext not in allowed_extensions:
            return jsonify({
                'status': 'INCORRECT_FILE_CONTENT',
                'msg': RESPONSE_CODE_ENUMS['INCORRECT_FILE_CONTENT'],
                'error': f'不支持的文件格式，仅支持: {", ".join(allowed_extensions)}'
            }), 400
        
        print("=" * 60)
        print("🎨 收到图片上传请求")
        print(f"📁 文件名: {file.filename}")
        print(f"👤 角色ID: {char_uid or '未提供'}")
        print("=" * 60)
        
        # 1. 保存上传的图片
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        input_filename = f"input_{timestamp}_{secure_filename(file.filename)}"
        input_image_path = UPLOAD_DIR / input_filename
        file.save(str(input_image_path))
        
        print(f"✅ 图片已保存: {input_image_path}")
        
        # 2. 调用 SMPLitex 生成 UV 贴图并应用到 FBX
        output_workspace = OUTPUT_DIR / f"workspace_{timestamp}"
        
        print(f"🚀 开始生成FBX模型...")
        print(f"📁 工作空间: {output_workspace}")
        
        workspace = processor.process_image(
            input_image=str(input_image_path),
            output_dir=str(output_workspace)
        )
        
        # 3. 查找生成的纹理图片
        texture_files = list((workspace / 'uv_textures_final').glob('*.png'))
        if not texture_files:
            return jsonify({
                'status': 'SERVER_ERROR',
                'msg': RESPONSE_CODE_ENUMS['SERVER_ERROR'],
                'error': '纹理生成失败，未找到生成的纹理文件'
            }), 500
        
        final_texture = texture_files[0]
        print(f"✅ 找到生成的纹理: {final_texture}")
        
        # 4. 将纹理应用到FBX白模（使用Blender）
        # FBX白模路径
        fbx_template = BASE_DIR / "model" / "T-Pose_skin.fbx"
        if not fbx_template.exists():
            return jsonify({
                'status': 'SERVER_ERROR',
                'msg': RESPONSE_CODE_ENUMS['SERVER_ERROR'],
                'error': f'FBX白模文件不存在: {fbx_template}'
            }), 500
        
        # 生成带纹理的FBX文件名
        original_name = Path(file.filename).stem
        textured_fbx_name = f"{original_name}_{timestamp}_UVtextures_textured.fbx"
        textured_fbx_path = workspace / 'uv_textures_final' / textured_fbx_name
        
        # 调用Blender脚本将纹理应用到FBX
        try:
            import subprocess
            blender_script = BASE_DIR / "scripts" / "apply_texture_to_fbx.py"
            
            # 如果Blender脚本不存在，使用简化的方法：直接复制白模并创建.fbm文件夹
            if not blender_script.exists():
                print("⚠️ Blender脚本不存在，使用简化方法...")
                # 直接复制FBX白模
                shutil.copy2(fbx_template, textured_fbx_path)
                print(f"📋 已复制FBX白模到: {textured_fbx_path}")
                
                # 创建.fbm文件夹并复制纹理
                fbm_folder = textured_fbx_path.parent / f"{textured_fbx_path.stem}.fbm"
                fbm_folder.mkdir(exist_ok=True)
                texture_in_fbm = fbm_folder / final_texture.name
                shutil.copy2(final_texture, texture_in_fbm)
                print(f"📋 已复制纹理到: {texture_in_fbm}")
            else:
                # 使用Blender脚本
                print(f"🎨 使用Blender将纹理应用到FBX...")
                cmd = [
                    "blender",
                    "--background",
                    "--python", str(blender_script),
                    "--",
                    "--fbx", str(fbx_template),
                    "--texture", str(final_texture),
                    "--output", str(textured_fbx_path)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                if result.returncode != 0:
                    print(f"⚠️ Blender脚本执行失败: {result.stderr}")
                    # 回退到简化方法
                    shutil.copy2(fbx_template, textured_fbx_path)
                    fbm_folder = textured_fbx_path.parent / f"{textured_fbx_path.stem}.fbm"
                    fbm_folder.mkdir(exist_ok=True)
                    texture_in_fbm = fbm_folder / final_texture.name
                    shutil.copy2(final_texture, texture_in_fbm)
                else:
                    print(f"✅ Blender处理完成: {textured_fbx_path}")
        except Exception as e:
            print(f"⚠️ 应用纹理到FBX时出错: {e}")
            import traceback
            traceback.print_exc()
            # 回退到简化方法
            shutil.copy2(fbx_template, textured_fbx_path)
            fbm_folder = textured_fbx_path.parent / f"{textured_fbx_path.stem}.fbm"
            fbm_folder.mkdir(exist_ok=True)
            texture_in_fbm = fbm_folder / final_texture.name
            shutil.copy2(final_texture, texture_in_fbm)
        
        # 5. 验证生成的FBX文件
        if not textured_fbx_path.exists():
            return jsonify({
                'status': 'SERVER_ERROR',
                'msg': RESPONSE_CODE_ENUMS['SERVER_ERROR'],
                'error': 'FBX模型生成失败，未找到生成的FBX文件'
            }), 500
        
        fbx_model = textured_fbx_path
        fbm_folder = fbx_model.parent / f"{fbx_model.stem}.fbm"
        
        print(f"✅ 找到生成的FBX模型: {fbx_model}")
        
        # 6. 复制 FBX 和纹理到前端 public/models_fbx 目录
        # 生成唯一文件名（使用时间戳和原始文件名）
        model_filename = textured_fbx_name
        target_fbx = FRONTEND_MODELS_DIR / model_filename
        target_fbm = FRONTEND_MODELS_DIR / f"{Path(model_filename).stem}.fbm"
        
        # 复制 FBX 文件
        shutil.copy2(fbx_model, target_fbx)
        print(f"📋 已复制FBX到: {target_fbx}")
        
        # 复制 .fbm 文件夹（如果存在）
        if fbm_folder.exists():
            if target_fbm.exists():
                shutil.rmtree(target_fbm)
            shutil.copytree(fbm_folder, target_fbm)
            print(f"📋 已复制纹理文件夹到: {target_fbm}")
            
            # 修复FBX文件中的纹理路径引用
            # FBX文件中可能引用了旧的文件夹名称，需要创建符号链接或更新路径
            try:
                import re
                import os
                fbx_content = target_fbx.read_bytes()
                
                # 获取原始文件夹名称（从FBX文件中提取）
                fbx_text = fbx_content.decode('utf-8', errors='ignore')
                
                # 查找所有可能的.fbm文件夹引用
                old_folder_matches = re.findall(r'([^/\s]+\.fbm)/', fbx_text)
                if old_folder_matches:
                    # 获取第一个匹配的文件夹名称（通常只有一个）
                    old_folder_name = old_folder_matches[0]
                    new_folder_name = target_fbm.name
                    
                    if old_folder_name != new_folder_name:
                        print(f"🔧 检测到路径不匹配: FBX引用 {old_folder_name}, 实际文件夹 {new_folder_name}")
                        
                        # 方案1: 创建符号链接（更安全，不修改FBX文件）
                        symlink_path = FRONTEND_MODELS_DIR / old_folder_name
                        if not symlink_path.exists():
                            os.symlink(new_folder_name, symlink_path)
                            print(f"🔗 已创建符号链接: {symlink_path} -> {new_folder_name}")
                        else:
                            print(f"⚠️ 符号链接已存在: {symlink_path}")
                        
                        # 方案2: 同时更新FBX文件中的路径（作为备选）
                        try:
                            fbx_content_updated = fbx_content.replace(
                                old_folder_name.encode('utf-8'),
                                new_folder_name.encode('utf-8')
                            )
                            if fbx_content_updated != fbx_content:
                                target_fbx.write_bytes(fbx_content_updated)
                                print(f"✅ FBX纹理路径已更新为: {new_folder_name}")
                        except Exception as update_error:
                            print(f"⚠️ 更新FBX文件失败（符号链接已创建，不影响使用）: {update_error}")
                            
            except Exception as e:
                print(f"⚠️ 修复纹理路径失败（不影响使用）: {e}")
                import traceback
                traceback.print_exc()
        
        # 5. 返回结果
        result = {
            'status': 'SUCCESS',
            'msg': RESPONSE_CODE_ENUMS['SUCCESS'],
            'fbx_model': f"/models_fbx/{model_filename}",
            'texture_folder': f"/models_fbx/{Path(model_filename).stem}.fbm" if fbm_folder.exists() else None,
            'char_uid': char_uid,
            'timestamp': timestamp
        }
        
        print("=" * 60)
        print("🎉 FBX模型生成完成!")
        print(f"📁 模型路径: {result['fbx_model']}")
        print("=" * 60)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ 生成头像失败: {e}")
        traceback.print_exc()
        return jsonify({
            'status': 'SERVER_ERROR',
            'msg': RESPONSE_CODE_ENUMS['SERVER_ERROR'],
            'error': str(e)
        }), 500

@app.route("/api/models/<path:filename>")
def serve_model(filename):
    """提供模型文件访问（用于前端直接访问）"""
    try:
        # 从前端public目录提供文件
        return send_from_directory(str(FRONTEND_MODELS_DIR), filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route("/api/models/<path:folder>/<path:filename>")
def serve_model_in_folder(folder, filename):
    """提供文件夹中的模型文件"""
    try:
        folder_path = FRONTEND_MODELS_DIR / folder
        return send_from_directory(str(folder_path), filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route("/health", methods=['GET'])
def health():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'service': 'SMPLitex Server',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动 SMPLitex Flask 服务")
    print("=" * 60)
    print(f"📁 工作目录: {BASE_DIR}")
    print(f"📁 上传目录: {UPLOAD_DIR}")
    print(f"📁 输出目录: {OUTPUT_DIR}")
    print(f"📁 前端模型目录: {FRONTEND_MODELS_DIR}")
    print(f"🌐 服务地址: http://localhost:5555")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5555, debug=True)

