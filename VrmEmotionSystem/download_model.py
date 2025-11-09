#!/usr/bin/env python3
"""
下载预训练模型脚本
将模型保存到 pre_model 目录
"""

import subprocess
import sys
import os
from pathlib import Path
from transformers import BertModel, BertTokenizer, BertConfig
import logging
from datetime import datetime

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def download_model(model_name: str = "hfl/chinese-bert-wwm-ext"):
    """下载并保存预训练模型"""
    try:
        # 创建保存目录
        save_dir = Path('pre_model')
        save_dir.mkdir(exist_ok=True)
        model_save_dir = save_dir / 'chinese-bert-wwm-ext'
        model_save_dir.mkdir(exist_ok=True)
        
        logger.info(f"🚀 开始下载模型: {model_name}")
        logger.info(f"📂 保存位置: {model_save_dir}")
        
        # 下载模型和tokenizer
        logger.info("⏳ 下载tokenizer...")
        tokenizer = BertTokenizer.from_pretrained(model_name)
        
        logger.info("⏳ 下载模型...")
        model = BertModel.from_pretrained(model_name)
        
        # 保存模型和tokenizer
        logger.info("💾 保存模型和tokenizer...")
        model.save_pretrained(str(model_save_dir))
        tokenizer.save_pretrained(str(model_save_dir))
        
        # 保存配置信息到文件
        config_path = model_save_dir / 'download_info.txt'
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(f"Model name: {model_name}\n")
            f.write(f"Download date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model size: {sum(p.numel() for p in model.parameters()):,} parameters\n")
        
        logger.info("✅ 模型下载完成！")
        logger.info(f"📊 模型信息:")
        logger.info(f"   - 参数量: {sum(p.numel() for p in model.parameters()):,}")
        logger.info(f"   - 词表大小: {len(tokenizer)}")
        logger.info(f"   - 隐藏层维度: {model.config.hidden_size}")
        
        # 修改配置文件中的模型路径
        update_model_path()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 下载失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def update_model_path():
    """更新配置文件中的模型路径"""
    config_file = Path('config.py')
    if not config_file.exists():
        logger.error("❌ 找不到配置文件: config.py")
        return
    
    try:
        # 读取配置文件
        with open(config_file, 'r', encoding='utf-8') as f:
            config_content = f.read()
        
        # 更新模型路径
        new_path = './pre_model/chinese-bert-wwm-ext'
        if '"classifier_model": "hfl/chinese-bert-wwm-ext"' in config_content:
            config_content = config_content.replace(
                '"classifier_model": "hfl/chinese-bert-wwm-ext"',
                f'"classifier_model": "{new_path}"'
            )
            
            # 保存更新后的配置
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_content)
            
            logger.info("✅ 配置文件已更新")
        else:
            logger.warning("⚠️ 未找到需要更新的配置项")
    
    except Exception as e:
        logger.error(f"❌ 更新配置文件失败: {str(e)}")

def main():
    """主函数"""
    logger.info("🚀 开始下载预训练模型...")
    
    # 检查是否已下载
    if (Path('pre_model') / 'chinese-bert-wwm-ext').exists():
        logger.warning("⚠️ 模型目录已存在")
        response = input("是否重新下载？(y/N): ").strip().lower()
        if response != 'y':
            logger.info("❌ 取消下载")
            return
        
    # 下载模型
    success = download_model()
    
    if success:
        logger.info("\n💡 下一步:")
        logger.info("1. 模型已保存到 pre_model/chinese-bert-wwm-ext/")
        logger.info("2. 配置文件已更新为使用本地模型")
        logger.info("3. 现在可以运行训练脚本了:")
        logger.info("   python train_with_augmented_data.py")
    else:
        logger.error("❌ 下载失败，请检查网络连接后重试")

if __name__ == "__main__":
    main() 