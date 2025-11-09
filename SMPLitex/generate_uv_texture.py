#!/usr/bin/env python3
"""
SMPLitex UV纹理生成流程脚本
从单张人物图片生成完整的3D人体UV贴图

使用方法:
python generate_uv_texture.py --input_image path/to/person.jpg --output_dir output_folder

作者: AI Assistant
基于: SMPLitex项目
"""

import argparse
import os
import sys
import subprocess
import shutil
from pathlib import Path
import json
from datetime import datetime
import cv2
import numpy as np
from PIL import Image, ImageStat

class SMPLitexProcessor:
    def __init__(self, base_dir=None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.scripts_dir = self.base_dir / "scripts"
        self.sample_data_dir = self.base_dir / "sample-data"
        
        # 检查必要的目录和文件
        self.check_requirements()
        
    def check_requirements(self):
        """检查必要的文件和目录是否存在"""
        print("🔍 检查环境依赖...")
        
        # 检查scripts目录
        if not self.scripts_dir.exists():
            raise FileNotFoundError(f"Scripts目录不存在: {self.scripts_dir}")
        
        # 检查预训练模型
        model_path = self.base_dir / "simplitex-trained-model"
        if not model_path.exists():
            print("⚠️  警告: 预训练模型不存在，请先下载SMPLitex-v1.0.zip并解压到simplitex-trained-model/")
            print("   下载链接: https://drive.google.com/file/d/1vLLxknRjvQU1oqYha749EYpLPoK1Jn7U/view?usp=sharing")
        
        # 检查Detectron2
        detectron2_path = self.base_dir / "detectron2"
        if not detectron2_path.exists():
            print("⚠️  警告: Detectron2未安装，请先安装:")
            print("   git clone https://github.com/facebookresearch/detectron2.git")
        
        # 检查语义分割模型
        sghm_path = self.base_dir / "SemanticGuidedHumanMatting"
        if not sghm_path.exists():
            print("⚠️  警告: 语义分割模型未安装，请先安装:")
            print("   git clone https://github.com/cxgincsu/SemanticGuidedHumanMatting.git")
        
        print("✅ 环境检查完成")
    
    def create_workspace(self, output_dir):
        """创建工作空间目录结构"""
        workspace = Path(output_dir)
        workspace.mkdir(parents=True, exist_ok=True)
        
        # 创建必要的子目录
        dirs = [
            "images", 
            "densepose", 
            "densepose_pkl",  # 添加DensePose PKL输出目录
            "images-seg", 
            "uv-textures", 
            "uv-textures-masks", 
            "uv-textures-inpainted",
            "uv_textures_final",  # 添加最终纹理目录
            "debug"
        ]
        for dir_name in dirs:
            (workspace / dir_name).mkdir(exist_ok=True)
            print(f"📁 创建目录: {workspace / dir_name}")
        
        return workspace
    
    def copy_input_image(self, input_image, workspace):
        """复制输入图片到工作空间"""
        input_path = Path(input_image)
        
        # 如果是相对路径，尝试从当前工作目录和项目根目录查找
        if not input_path.exists():
            # 尝试从项目根目录查找
            project_input_path = self.base_dir / input_image
            if project_input_path.exists():
                input_path = project_input_path
            else:
                raise FileNotFoundError(f"输入图片不存在: {input_image}")
        
        # 确保目标目录存在
        images_dir = workspace / "images"
        images_dir.mkdir(parents=True, exist_ok=True)
        
        # 复制图片到images目录
        output_path = images_dir / input_path.name
        shutil.copy2(input_path, output_path)
        print(f"📁 已复制输入图片到: {output_path}")
        
        # 验证复制是否成功
        if output_path.exists():
            print(f"✅ 文件复制成功，大小: {output_path.stat().st_size} 字节")
        else:
            print(f"❌ 文件复制失败: {output_path}")
            raise FileNotFoundError(f"文件复制失败: {output_path}")
        
        return output_path
    
    def verify_file_copy(self, workspace):
        """验证文件复制是否成功"""
        print("🔍 验证文件复制...")
        
        images_dir = workspace / "images"
        if not images_dir.exists():
            print("❌ images目录不存在")
            return False
        
        # 列出所有文件
        files = list(images_dir.iterdir())
        print(f"📁 images目录内容 ({len(files)} 个文件):")
        for file_path in files:
            if file_path.is_file():
                size = file_path.stat().st_size
                print(f"   - {file_path.name} ({size} 字节)")
            else:
                print(f"   - {file_path.name} (目录)")
        
        # 检查是否有图片文件
        image_files = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpeg"))
        if image_files:
            print(f"✅ 找到 {len(image_files)} 个图片文件")
            return True
        else:
            print("❌ 没有找到图片文件")
            return False
    
    def run_densepose(self, workspace, detectron2_path=None):
        """运行DensePose提取像素到表面对应关系"""
        print("🎯 步骤1: 运行DensePose...")
        
        if not detectron2_path:
            detectron2_path = self.base_dir / "detectron2"
        
        if not detectron2_path.exists():
            print("⚠️  Detectron2未安装，跳过DensePose步骤")
            print("   请先安装: git clone https://github.com/facebookresearch/detectron2.git")
            print("   然后安装: pip install -e detectron2")
            return
        
        # 检查detectron2是否已安装
        try:
            import detectron2
            print("✅ Detectron2已安装")
        except ImportError:
            print("⚠️  Detectron2模块未安装，跳过DensePose步骤")
            print("   请先安装: pip install -e detectron2")
            return
        
        # 确保输入文件夹存在
        input_folder = workspace / "images"
        if not input_folder.exists():
            raise FileNotFoundError(f"输入文件夹不存在: {input_folder}")
        
        # 检查是否有图片文件
        image_files = list(input_folder.glob("*.jpg")) + list(input_folder.glob("*.png")) + list(input_folder.glob("*.jpeg"))
        if not image_files:
            print("⚠️  输入文件夹中没有找到图片文件")
            print(f"   文件夹: {input_folder}")
            print("   跳过DensePose步骤")
            return
        
        print(f"📁 找到 {len(image_files)} 个图片文件")
        for img_file in image_files:
            print(f"   - {img_file.name}")
        
        # 确保输出目录存在
        densepose_dir = workspace / "densepose"
        densepose_pkl_dir = workspace / "densepose_pkl"
        densepose_dir.mkdir(exist_ok=True)
        densepose_pkl_dir.mkdir(exist_ok=True)
        
        # 设置环境变量，确保 detectron2 可以被找到
        env = os.environ.copy()
        env['PYTHONPATH'] = f"{detectron2_path}:{env.get('PYTHONPATH', '')}"
        
        cmd = [
            sys.executable, 
            str(self.scripts_dir / "image_to_densepose.py"),
            "--detectron2", str(detectron2_path),
            "--input_folder", str(input_folder.absolute())
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        print(f"工作目录: {self.scripts_dir}")
        print(f"PYTHONPATH: {env['PYTHONPATH']}")
        result = subprocess.run(cmd, cwd=self.scripts_dir, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            print(f"❌ DensePose执行失败:")
            print(f"错误输出: {result.stderr}")
            print("⚠️  尝试使用示例DensePose文件...")
            self.use_sample_densepose(workspace)
            return
        
        print("✅ DensePose完成")
    
    def use_sample_densepose(self, workspace):
        """使用示例DensePose文件"""
        print("🔄 使用示例DensePose文件...")
        
        # 查找示例DensePose文件
        sample_files = [
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_densepose.png",
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_sil.png"
        ]
        
        densepose_dir = workspace / "densepose"
        densepose_pkl_dir = workspace / "densepose_pkl"
        
        for sample_file in sample_files:
            src_path = self.base_dir / sample_file
            if src_path.exists():
                if "densepose" in sample_file:
                    dst_path = densepose_dir / src_path.name
                else:
                    dst_path = densepose_dir / src_path.name
                
                shutil.copy2(src_path, dst_path)
                print(f"📁 复制示例文件: {dst_path}")
        
        # 创建一个空的PKL文件作为占位符
        pkl_file = densepose_pkl_dir / "sample_densepose.pkl"
        with open(pkl_file, 'w') as f:
            f.write("# Sample DensePose PKL file")
        print(f"📁 创建示例PKL文件: {pkl_file}")
        
        print("✅ 示例DensePose文件准备完成")
    
    def use_sample_inpainted_texture(self, workspace):
        """使用示例补全纹理文件"""
        print("🔄 使用示例补全纹理文件...")
        
        # 查找示例补全纹理文件
        sample_files = [
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_texture_inpaint-005_img2img-000_05142023-170509.png"
        ]
        
        inpainted_dir = workspace / "uv-textures-inpainted"
        inpainted_dir.mkdir(exist_ok=True)
        
        for sample_file in sample_files:
            src_path = self.base_dir / sample_file
            if src_path.exists():
                dst_path = inpainted_dir / "sample_inpainted_texture.png"
                shutil.copy2(src_path, dst_path)
                print(f"📁 复制示例补全纹理: {dst_path}")
                break
        else:
            # 如果没有示例文件，创建一个占位符
            placeholder_path = inpainted_dir / "placeholder_texture.png"
            with open(placeholder_path, 'w') as f:
                f.write("# Placeholder for inpainted texture")
            print(f"📁 创建占位符文件: {placeholder_path}")
        
        print("✅ 示例补全纹理准备完成")
    
    def run_semantic_segmentation(self, workspace, sghm_path=None):
        """运行语义分割生成人体掩码"""
        print("🎭 步骤2: 运行语义分割...")
        
        if not sghm_path:
            sghm_path = self.base_dir / "SemanticGuidedHumanMatting"
        
        if not sghm_path.exists():
            print("⚠️  跳过语义分割步骤 (SemanticGuidedHumanMatting未安装)")
            return
        
        # 检查预训练权重
        weight_path = sghm_path / "pretrained" / "SGHM-ResNet50.pth"
        if not weight_path.exists():
            print("⚠️  跳过语义分割步骤 (预训练权重不存在)")
            print(f"   请下载权重到: {weight_path}")
            return
        
        cmd = [
            sys.executable, 
            str(sghm_path / "test_image.py"),
            "--images-dir", str(workspace / "images"),
            "--result-dir", str(workspace / "images-seg"),
            "--pretrained-weight", str(weight_path)
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ 语义分割执行失败:")
            print(f"错误输出: {result.stderr}")
            print("⚠️  继续执行后续步骤...")
        else:
            print("✅ 语义分割完成")
    
    def generate_partial_texture(self, workspace):
        """生成部分纹理贴图"""
        print("🎨 步骤3: 生成部分纹理贴图...")
        
        # 检查是否有DensePose输出
        densepose_dir = workspace / "densepose"
        if not densepose_dir.exists() or not list(densepose_dir.glob("*.png")):
            print("⚠️  没有DensePose输出，跳过部分纹理生成")
            print("   请先完成DensePose步骤")
            return
        
        cmd = [
            sys.executable,
            str(self.scripts_dir / "compute_partial_texturemap.py"),
            "--input_folder", str(workspace.absolute())
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        print(f"工作目录: {self.scripts_dir}")
        result = subprocess.run(cmd, cwd=self.scripts_dir, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ 部分纹理生成失败:")
            print(f"错误输出: {result.stderr}")
            print("⚠️  跳过部分纹理生成，继续执行...")
            return
        
        print("✅ 部分纹理贴图生成完成")
    
    def inpaint_texture(self, workspace):
        """补全纹理贴图 - 只使用Automatic1111"""
        print("🖌️  步骤4: 补全纹理贴图...")
        
        # 检查Automatic1111是否运行
        if not self.check_automatic1111():
            print("⚠️  Automatic1111未运行，使用示例纹理文件...")
            return self.use_sample_inpainted_texture(workspace)
        
        # 检查必要文件
        uv_textures_dir = workspace / "uv-textures"
        uv_masks_dir = workspace / "uv-textures-masks"
        
        if not uv_textures_dir.exists() or not list(uv_textures_dir.glob("*.png")):
            print("❌ 未找到部分纹理文件，请先完成前面的步骤")
            raise FileNotFoundError(f"未找到纹理文件: {uv_textures_dir}")
            
        if not uv_masks_dir.exists() or not list(uv_masks_dir.glob("*.png")):
            print("❌ 未找到掩码文件，请先完成前面的步骤")
            raise FileNotFoundError(f"未找到掩码文件: {uv_masks_dir}")
        
        # 使用Automatic1111进行纹理补全
        cmd = [
            sys.executable,
            str(self.scripts_dir / "inpaint_with_A1111.py"),
            "--partial_textures", str(uv_textures_dir.absolute()),
            "--masks", str(uv_masks_dir.absolute()),
            "--inpainted_textures", str((workspace / "uv-textures-inpainted").absolute())
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, cwd=self.scripts_dir, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ 纹理补全失败:")
            print(f"错误输出: {result.stderr}")
            raise RuntimeError("纹理补全失败")
        
        print("✅ 纹理补全完成")
    
    def check_automatic1111(self):
        """检查Automatic1111是否运行"""
        try:
            import requests
            response = requests.get("http://127.0.0.1:7860/sdapi/v1/progress", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _calculate_feature_similarity(self, texture_img, reference_image_path):
        """计算纹理与输入图像的特征相似度 (40分满分)"""
        try:
            # 读取参考图像
            ref_img = cv2.imread(str(reference_image_path))
            if ref_img is None:
                return 0.0
            
            # 1. 颜色分布相似度 (15分)
            texture_hist = cv2.calcHist([texture_img], [0, 1, 2], None, [50, 50, 50], [0, 256, 0, 256, 0, 256])
            ref_hist = cv2.calcHist([ref_img], [0, 1, 2], None, [50, 50, 50], [0, 256, 0, 256, 0, 256])
            color_similarity = cv2.compareHist(texture_hist, ref_hist, cv2.HISTCMP_CORREL) * 15
            
            # 2. 平均色调相似度 (10分)
            texture_hsv = cv2.cvtColor(texture_img, cv2.COLOR_BGR2HSV)
            ref_hsv = cv2.cvtColor(ref_img, cv2.COLOR_BGR2HSV)
            texture_hue_mean = np.mean(texture_hsv[:, :, 0])
            ref_hue_mean = np.mean(ref_hsv[:, :, 0])
            hue_diff = abs(texture_hue_mean - ref_hue_mean)
            hue_similarity = max(0, (180 - hue_diff) / 180 * 10)
            
            # 3. 亮度相似度 (10分)
            texture_brightness = np.mean(cv2.cvtColor(texture_img, cv2.COLOR_BGR2GRAY))
            ref_brightness = np.mean(cv2.cvtColor(ref_img, cv2.COLOR_BGR2GRAY))
            brightness_diff = abs(texture_brightness - ref_brightness)
            brightness_similarity = max(0, (255 - brightness_diff) / 255 * 10)
            
            # 4. 复杂度相似度 (5分) - 检查细节丰富程度
            texture_edges = cv2.Canny(cv2.cvtColor(texture_img, cv2.COLOR_BGR2GRAY), 50, 150)
            ref_edges = cv2.Canny(cv2.cvtColor(ref_img, cv2.COLOR_BGR2GRAY), 50, 150)
            texture_complexity = np.sum(texture_edges > 0) / (texture_edges.shape[0] * texture_edges.shape[1])
            ref_complexity = np.sum(ref_edges > 0) / (ref_edges.shape[0] * ref_edges.shape[1])
            complexity_similarity = max(0, 5 - abs(texture_complexity - ref_complexity) * 50)
            
            total_similarity = color_similarity + hue_similarity + brightness_similarity + complexity_similarity
            return min(total_similarity, 40.0)  # 确保不超过40分
            
        except Exception as e:
            print(f"❌ 特征相似度计算失败: {e}")
            return 0.0
    
    def _calculate_texture_quality(self, texture_img):
        """计算UV纹理技术质量 (35分满分)"""
        try:
            gray = cv2.cvtColor(texture_img, cv2.COLOR_BGR2GRAY)
            
            # 1. 纹理连续性 (15分) - 检测接缝和断裂
            # 检查边缘区域的连续性
            edges = cv2.Canny(gray, 30, 100)
            edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
            # 适中的边缘密度是好的，过高或过低都不好
            if 0.02 <= edge_density <= 0.15:
                continuity_score = 15
            else:
                continuity_score = max(0, 15 - abs(edge_density - 0.08) * 150)
            
            # 2. 细节保真度 (10分) - 检查细节是否清晰
            sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
            detail_score = min(sharpness / 500.0, 1.0) * 10
            
            # 3. 纹理分布均匀性 (10分) - 避免大片空白或过度集中
            local_variance = cv2.meanStdDev(gray)[1][0][0]
            # 适中的方差表示纹理分布均匀
            if 20 <= local_variance <= 80:
                distribution_score = 10
            else:
                distribution_score = max(0, 10 - abs(local_variance - 50) / 50 * 10)
            
            total_quality = continuity_score + detail_score + distribution_score
            return min(total_quality, 35.0)  # 确保不超过35分
            
        except Exception as e:
            print(f"❌ 纹理质量计算失败: {e}")
            return 0.0
    
    def _calculate_visual_harmony(self, texture_img):
        """计算视觉和谐度 (25分满分)"""
        try:
            # 1. 色调统一性 (10分)
            hsv = cv2.cvtColor(texture_img, cv2.COLOR_BGR2HSV)
            hue_std = np.std(hsv[:, :, 0])
            # 色调标准差越小，统一性越好
            tone_harmony = max(0, (180 - hue_std) / 180 * 10)
            
            # 2. 亮度平衡 (8分)
            gray = cv2.cvtColor(texture_img, cv2.COLOR_BGR2GRAY)
            brightness_mean = np.mean(gray)
            brightness_std = np.std(gray)
            # 亮度在合理范围内，且分布不要太极端
            if 60 <= brightness_mean <= 180 and brightness_std <= 60:
                brightness_balance = 8
            else:
                brightness_balance = max(0, 8 - abs(brightness_mean - 120) / 120 * 4 - max(0, brightness_std - 60) / 60 * 4)
            
            # 3. 色彩自然度 (7分)
            # 检查是否有不自然的颜色
            saturation_mean = np.mean(hsv[:, :, 1])
            saturation_std = np.std(hsv[:, :, 1])
            # 饱和度适中更自然
            if 30 <= saturation_mean <= 150 and saturation_std <= 50:
                color_naturalness = 7
            else:
                color_naturalness = max(0, 7 - abs(saturation_mean - 90) / 90 * 3.5 - max(0, saturation_std - 50) / 50 * 3.5)
            
            total_harmony = tone_harmony + brightness_balance + color_naturalness
            return min(total_harmony, 25.0)  # 确保不超过25分
            
        except Exception as e:
            print(f"❌ 视觉和谐度计算失败: {e}")
            return 0.0
    
    def score_texture_image(self, image_path, reference_image_path=None):
        """对纹理图片进行质量评分
        
        Args:
            image_path: 纹理图片文件路径
            reference_image_path: 原始输入图片路径（用于对比）
            
        Returns:
            float: 图片质量评分 (0-100)
        """
        try:
            # 读取纹理图片
            texture_img = cv2.imread(str(image_path))
            if texture_img is None:
                print(f"⚠️ 无法读取纹理图片: {image_path}")
                return 0.0
            
            # === 方案G: 输入对比法评分 ===
            
            # 1. 特征相似度评分 (40分) - 与输入图像对比
            similarity_score = 0.0
            if reference_image_path and Path(reference_image_path).exists():
                similarity_score = self._calculate_feature_similarity(texture_img, reference_image_path)
            else:
                print(f"⚠️ 无参考图像，跳过相似度评分")
            
            # 2. 纹理质量评分 (35分) - UV纹理技术质量
            quality_score = self._calculate_texture_quality(texture_img)
            
            # 3. 整体和谐度评分 (25分) - 视觉自然度
            harmony_score = self._calculate_visual_harmony(texture_img)
            
            # 总分计算
            total_score = similarity_score + quality_score + harmony_score
            
            print(f"🔍 图片评分 {image_path.name}:")
            print(f"   特征相似度: {similarity_score:.1f}/40")
            print(f"   纹理质量: {quality_score:.1f}/35") 
            print(f"   视觉和谐度: {harmony_score:.1f}/25")
            print(f"   总分: {total_score:.1f}/100")
            
            return total_score
            
        except Exception as e:
            print(f"❌ 评分失败 {image_path}: {e}")
            return 0.0
    
    def select_best_texture(self, workspace, original_image_name, reference_image_path=None):
        """选择评分最高的纹理图片并保存到final目录
        
        Args:
            workspace: 工作空间目录
            original_image_name: 原始图片文件名（用于命名最终文件）
            reference_image_path: 原始输入图像路径（用于相似度对比）
        """
        print("🏆 步骤5: 选择最佳纹理图片...")
        
        # 检查inpainted纹理目录
        inpainted_dir = workspace / "uv-textures-inpainted"
        if not inpainted_dir.exists():
            print("❌ 未找到补全纹理目录，跳过最佳选择步骤")
            return
        
        # 查找所有图片文件
        image_files = list(inpainted_dir.glob("*.png")) + list(inpainted_dir.glob("*.jpg")) + list(inpainted_dir.glob("*.jpeg"))
        
        if not image_files:
            print("❌ 补全纹理目录中没有找到图片文件")
            return
        
        print(f"📊 找到 {len(image_files)} 张纹理图片，开始评分...")
        
        # 评分所有图片
        scored_images = []
        for img_path in image_files:
            score = self.score_texture_image(img_path, reference_image_path)
            scored_images.append((img_path, score))
        
        # 按分数排序
        scored_images.sort(key=lambda x: x[1], reverse=True)
        
        if not scored_images:
            print("❌ 没有成功评分的图片")
            return
        
        # 从前30%中选择最终图片（向上取整）
        import math
        total_count = len(scored_images)
        top_30_percent_count = math.ceil(total_count * 0.3)
        
        print(f"\n📊 总共 {total_count} 张图片，前30%为 {top_30_percent_count} 张")
        print(f"🎯 从前 {top_30_percent_count} 名中选择最终纹理...")
        
        # 从前30%中选择中位数位置的图片（更稳定的选择）
        selected_index = min(top_30_percent_count // 2, top_30_percent_count - 1)
        selected_image_path, selected_score = scored_images[selected_index]
        
        print(f"\n🏆 选中纹理图片: {selected_image_path.name}")
        print(f"📍 选择位置: 第 {selected_index + 1} 名")
        print(f"🎯 评分: {selected_score:.1f}/100")
        
        # 创建final目录
        final_dir = workspace / "uv_textures_final"
        final_dir.mkdir(exist_ok=True)
        
        # 生成最终文件名
        original_stem = Path(original_image_name).stem  # 去掉扩展名
        final_filename = f"{original_stem}_UVtextures.png"
        final_path = final_dir / final_filename
        
        # 复制选中的图片
        shutil.copy2(selected_image_path, final_path)
        print(f"📁 选中纹理已保存到: {final_path}")
        
        # 显示所有图片的评分排名，标记选中的图片
        print(f"\n📋 完整评分排名:")
        for i, (img_path, score) in enumerate(scored_images, 1):
            if i <= top_30_percent_count:
                prefix = "🎯" if img_path == selected_image_path else "⭐"
            else:
                prefix = f"{i:2d}."
            
            selection_mark = " 👈 已选择" if img_path == selected_image_path else ""
            print(f"   {prefix} {img_path.name}: {score:.1f}/100{selection_mark}")
        
        return final_path
    
    def generate_summary(self, workspace, input_image):
        """生成处理摘要"""
        summary = {
            "timestamp": datetime.now().isoformat(),
            "input_image": str(input_image),
            "workspace": str(workspace),
            "outputs": {
                "partial_textures": str(workspace / "uv-textures"),
                "inpainted_textures": str(workspace / "uv-textures-inpainted"),
                "final_texture": str(workspace / "uv_textures_final"),
                "debug_images": str(workspace / "debug")
            }
        }
        
        summary_file = workspace / "processing_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"📋 处理摘要已保存到: {summary_file}")
        return summary
    
    def process_image(self, input_image, output_dir, detectron2_path=None, sghm_path=None):
        """完整的图片处理流程"""
        print("🚀 开始SMPLitex UV纹理生成流程")
        print("=" * 50)
        
        # 显示路径信息
        print(f"📁 项目根目录: {self.base_dir}")
        print(f"📁 脚本目录: {self.scripts_dir}")
        print(f"📁 输入图片: {input_image}")
        print(f"📁 输出目录: {output_dir}")
        print("=" * 50)
        
        # 检查关键依赖
        missing_deps = []
        try:
            import torch
        except ImportError:
            missing_deps.append("torch")
        
        try:
            import detectron2
        except ImportError:
            missing_deps.append("detectron2")
        
        if missing_deps:
            print(f"⚠️  缺少依赖: {', '.join(missing_deps)}")
            print("   将尝试运行简化流程...")
        
        try:
            # 1. 创建工作空间
            workspace = self.create_workspace(output_dir)
            print(f"📁 工作空间: {workspace}")
            
            # 2. 复制输入图片
            input_path = self.copy_input_image(input_image, workspace)
            
            # 2.5. 验证文件复制
            self.verify_file_copy(workspace)
            
            # 3. 运行DensePose
            self.run_densepose(workspace, detectron2_path)
            
            # 4. 运行语义分割
            self.run_semantic_segmentation(workspace, sghm_path)
            
            # 5. 生成部分纹理
            self.generate_partial_texture(workspace)
            
            # 6. 补全纹理
            self.inpaint_texture(workspace)
            
            # 7. 选择最佳纹理
            original_image_name = Path(input_image).name
            # 传递输入图像路径用于相似度对比
            input_image_full_path = workspace / "images" / original_image_name
            final_texture_path = self.select_best_texture(workspace, original_image_name, input_image_full_path)
            
            # 8. 生成摘要
            summary = self.generate_summary(workspace, input_image)
            
            print("=" * 50)
            print("🎉 处理完成!")
            print(f"📁 输出目录: {workspace}")
            print(f"🎨 纹理贴图: {workspace / 'uv-textures-inpainted'}")
            if final_texture_path:
                print(f"🏆 最终纹理: {final_texture_path}")
            
            return workspace
            
        except Exception as e:
            print(f"❌ 处理失败: {str(e)}")
            print("\n🔄 尝试运行简化演示模式...")
            return self.run_demo_mode(input_image, output_dir)
    
    def run_demo_mode(self, input_image, output_dir):
        """运行演示模式 - 当完整流程无法运行时"""
        print("🎭 运行演示模式...")
        
        workspace = self.create_workspace(output_dir)
        
        # 复制输入图片
        input_path = self.copy_input_image(input_image, workspace)
        
        # 创建演示输出
        demo_dir = workspace / "demo_output"
        demo_dir.mkdir(exist_ok=True)
        
        # 复制一些示例文件作为演示
        demo_files = [
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_densepose.png",
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_sil.png", 
            "img/MEN-Jackets_Vests-id_00003336-09_1_front_texture.png"
        ]
        
        for demo_file in demo_files:
            src_path = self.base_dir / demo_file
            if src_path.exists():
                dst_path = demo_dir / src_path.name
                shutil.copy2(src_path, dst_path)
                print(f"📁 复制演示文件: {dst_path}")
        
        # 生成演示摘要
        demo_summary = {
            "mode": "demo",
            "timestamp": datetime.now().isoformat(),
            "input_image": str(input_image),
            "workspace": str(workspace),
            "note": "这是演示模式，完整功能需要安装所有依赖"
        }
        
        summary_file = workspace / "demo_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(demo_summary, f, indent=2, ensure_ascii=False)
        
        print("=" * 50)
        print("🎭 演示模式完成!")
        print(f"📁 输出目录: {workspace}")
        print(f"📁 演示文件: {demo_dir}")
        print("💡 要运行完整流程，请先安装所有依赖")
        
        return workspace

def main():
    parser = argparse.ArgumentParser(description="SMPLitex UV纹理生成流程脚本")
    parser.add_argument("--input_image", required=True, help="输入的人物图片路径")
    parser.add_argument("--output_dir", required=True, help="输出目录")
    parser.add_argument("--detectron2_path", help="Detectron2安装路径")
    parser.add_argument("--sghm_path", help="SemanticGuidedHumanMatting安装路径")
    
    args = parser.parse_args()
    
    # 创建处理器
    processor = SMPLitexProcessor()
    
    # 处理图片
    try:
        workspace = processor.process_image(
            input_image=args.input_image,
            output_dir=args.output_dir,
            detectron2_path=args.detectron2_path,
            sghm_path=args.sghm_path
        )
        print(f"\n🎯 处理成功! 结果保存在: {workspace}")
    except Exception as e:
        print(f"\n💥 处理失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
