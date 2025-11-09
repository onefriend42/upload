#!/usr/bin/env python3
"""
环境配置脚本
用于配置VRM情感映射系统的运行环境
"""

import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("🔍 检查Python版本...")
    if sys.version_info < (3, 7):
        print("❌ Python版本过低，需要Python 3.7+")
        return False
    print(f"✅ Python版本: {sys.version}")
    return True

def install_requirements():
    """安装依赖包"""
    print("📦 安装依赖包...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt文件不存在")
        return False
    
    try:
        # 升级pip
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # 安装依赖
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                      check=True)
        print("✅ 依赖包安装成功")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装依赖包失败: {e}")
        return False

def create_directories():
    """创建必要的目录"""
    print("📁 创建项目目录...")
    
    directories = ["data", "models", "logs"]
    base_dir = Path(__file__).parent
    
    for dir_name in directories:
        dir_path = base_dir / dir_name
        dir_path.mkdir(exist_ok=True)
        print(f"✅ 创建目录: {dir_path}")

def check_required_files():
    """检查必需的文件"""
    print("📋 检查必需文件...")
    
    required_files = [
        "config.py",
        "emotion_categories.json", 
        "word_library.json",
        "vrm_parameters.json",
        "data_preparation.py"
    ]
    
    base_dir = Path(__file__).parent
    missing_files = []
    
    for file_name in required_files:
        file_path = base_dir / file_name
        if file_path.exists():
            print(f"✅ 文件存在: {file_name}")
        else:
            print(f"❌ 文件缺失: {file_name}")
            missing_files.append(file_name)
    
    return len(missing_files) == 0

def test_imports():
    """测试关键模块导入"""
    print("🧪 测试模块导入...")
    
    test_modules = [
        ("torch", "PyTorch"),
        ("transformers", "Transformers"),
        ("numpy", "NumPy"),
        ("pandas", "Pandas"),
        ("sklearn", "Scikit-learn"),
        ("jieba", "Jieba")
    ]
    
    failed_imports = []
    
    for module_name, display_name in test_modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name} 导入成功")
        except ImportError:
            print(f"❌ {display_name} 导入失败")
            failed_imports.append(display_name)
    
    return len(failed_imports) == 0

def main():
    """主函数"""
    print("🚀 开始配置VRM情感映射系统环境...")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        return False
    
    print()
    
    # 创建目录
    create_directories()
    
    print()
    
    # 检查必需文件
    if not check_required_files():
        print("❌ 缺少必需文件，请检查项目完整性")
        return False
    
    print()
    
    # 安装依赖
    if not install_requirements():
        return False
    
    print()
    
    # 测试导入
    if not test_imports():
        print("❌ 部分模块导入失败，请检查安装")
        return False
    
    print()
    print("🎉 环境配置完成！")
    print("📋 接下来你可以运行:")
    print("   python generate_training_data.py  # 生成训练数据")
    print("   python training_pipeline.py       # 训练模型")
    print("   python main.py                    # 测试系统")
    print("   python inference_api.py           # 启动API服务")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 