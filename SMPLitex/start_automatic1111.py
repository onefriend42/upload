#!/usr/bin/env python3
"""
Automatic1111 启动脚本
用于SMPLitex纹理补全
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

class Automatic1111Launcher:
    def __init__(self, webui_path=None, model_path=None):
        """
        初始化Automatic1111启动器
        
        Args:
            webui_path: stable-diffusion-webui路径
            model_path: SMPLitex模型路径
        """
        self.base_dir = Path(__file__).parent
        self.webui_path = Path(webui_path) if webui_path else self.base_dir / "stable-diffusion-webui"
        self.model_path = Path(model_path) if model_path else self.webui_path / "models" / "Stable-diffusion" / "SMPLitex-v1.0.ckpt"
        
        # API配置
        self.api_url = "http://127.0.0.1:7860"
        self.api_timeout = 300  # 5分钟超时
        
    def check_webui_installation(self):
        """检查Automatic1111是否已安装"""
        print("🔍 检查Automatic1111安装...")
        
        if not self.webui_path.exists():
            print(f"❌ 未找到stable-diffusion-webui: {self.webui_path}")
            print("请先安装:")
            print("git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git")
            return False
            
        webui_script = self.webui_path / "webui.sh"
        if not webui_script.exists():
            print(f"❌ 未找到启动脚本: {webui_script}")
            return False
            
        print("✅ Automatic1111已安装")
        return True
    
    def check_model(self):
        """检查SMPLitex模型"""
        print("🔍 检查SMPLitex模型...")
        
        # 检查模型文件
        if not self.model_path.exists():
            print(f"❌ 未找到SMPLitex模型: {self.model_path}")
            print("请下载模型:")
            print("https://drive.google.com/file/d/1MMqosTOa-lvl5EOjK2aqAhPBL8p7UzGp/view?usp=sharing")
            return False
            
        # 检查模型目录
        models_dir = self.webui_path / "models" / "Stable-diffusion"
        models_dir.mkdir(parents=True, exist_ok=True)
        
        # 复制模型到正确位置
        target_model = models_dir / "SMPLitex-v1.0.ckpt"
        if not target_model.exists():
            print(f"📁 复制模型到: {target_model}")
            import shutil
            shutil.copy2(self.model_path, target_model)
        
        print("✅ SMPLitex模型已准备")
        return True
    
    def is_webui_running(self):
        """检查WebUI是否已运行"""
        try:
            response = requests.get(f"{self.api_url}/sdapi/v1/progress", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def start_webui(self):
        """启动Automatic1111 WebUI"""
        print("🚀 启动Automatic1111...")
        
        if self.is_webui_running():
            print("✅ Automatic1111已在运行")
            return True
            
        # 设置环境变量
        env = os.environ.copy()
        env['COMMANDLINE_ARGS'] = '--api --disable-safe-unpickle --no-half --no-half-vae'
        
        # 启动命令
        webui_script = self.webui_path / "webui.sh"
        
        print(f"📁 工作目录: {self.webui_path}")
        print(f"🔧 启动参数: {env['COMMANDLINE_ARGS']}")
        print("⏳ 正在启动，请稍候...")
        
        # 启动WebUI (后台运行)
        try:
            process = subprocess.Popen(
                [str(webui_script)],
                cwd=self.webui_path,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待启动完成
            print("⏳ 等待WebUI启动...")
            for i in range(60):  # 最多等待5分钟
                if self.is_webui_running():
                    print("✅ Automatic1111启动成功!")
                    print(f"🌐 Web界面: {self.api_url}")
                    print(f"🔌 API地址: {self.api_url}/docs")
                    return True
                    
                time.sleep(5)
                print(f"⏳ 等待中... ({i*5}s)")
            
            print("❌ 启动超时")
            return False
            
        except Exception as e:
            print(f"❌ 启动失败: {e}")
            return False
    
    def wait_for_api(self):
        """等待API就绪"""
        print("⏳ 等待API就绪...")
        
        for i in range(60):
            try:
                response = requests.get(f"{self.api_url}/sdapi/v1/progress", timeout=5)
                if response.status_code == 200:
                    print("✅ API已就绪")
                    return True
            except:
                pass
                
            time.sleep(5)
            print(f"⏳ 等待API... ({i*5}s)")
        
        print("❌ API启动超时")
        return False
    
    def set_model(self):
        """设置SMPLitex模型"""
        print("🎯 设置SMPLitex模型...")
        
        try:
            # 获取可用模型列表
            response = requests.get(f"{self.api_url}/sdapi/v1/sd-models")
            if response.status_code != 200:
                print("❌ 无法获取模型列表")
                return False
                
            models = response.json()
            smplitex_model = None
            
            for model in models:
                if "SMPLitex" in model.get("title", ""):
                    smplitex_model = model["title"]
                    break
            
            if not smplitex_model:
                print("❌ 未找到SMPLitex模型")
                print("请确保模型已复制到models/Stable-diffusion/目录")
                return False
            
            # 设置模型
            payload = {"sd_model_checkpoint": smplitex_model}
            response = requests.post(f"{self.api_url}/sdapi/v1/options", json=payload)
            
            if response.status_code == 200:
                print(f"✅ 已设置模型: {smplitex_model}")
                return True
            else:
                print("❌ 设置模型失败")
                return False
                
        except Exception as e:
            print(f"❌ 设置模型出错: {e}")
            return False
    
    def launch(self):
        """完整启动流程"""
        print("🚀 SMPLitex Automatic1111 启动器")
        print("=" * 50)
        
        # 1. 检查安装
        if not self.check_webui_installation():
            return False
            
        # 2. 检查模型
        if not self.check_model():
            return False
            
        # 3. 启动WebUI
        if not self.start_webui():
            return False
            
        # 4. 等待API
        if not self.wait_for_api():
            return False
            
        # 5. 设置模型
        if not self.set_model():
            print("⚠️  模型设置失败，请手动在Web界面选择SMPLitex模型")
        
        print("=" * 50)
        print("🎉 Automatic1111启动完成!")
        print(f"🌐 Web界面: {self.api_url}")
        print("💡 现在可以运行SMPLitex纹理生成流程")
        print("=" * 50)
        
        return True

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="启动Automatic1111用于SMPLitex")
    parser.add_argument("--webui_path", help="stable-diffusion-webui路径")
    parser.add_argument("--model_path", help="SMPLitex模型路径")
    
    args = parser.parse_args()
    
    launcher = Automatic1111Launcher(
        webui_path=args.webui_path,
        model_path=args.model_path
    )
    
    success = launcher.launch()
    if not success:
        print("❌ 启动失败")
        sys.exit(1)
    
    # 保持运行
    try:
        print("\n按 Ctrl+C 退出...")
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n👋 再见!")

if __name__ == "__main__":
    main()
