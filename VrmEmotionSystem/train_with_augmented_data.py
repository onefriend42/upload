#!/usr/bin/env python3
"""
直接使用CSV数据集训练脚本 - 不使用数据增强
"""

import logging
from pathlib import Path
from training_pipeline import TrainingPipeline
from data_preparation import DataPreparation
import json
import config as cfg

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_csv_training():
    """直接使用CSV数据集进行训练"""
    try:
        logger.info("�� 开始使用CSV数据集训练...")
        
        # 步骤1: 从CSV准备训练数据
        logger.info("�� 从CSV文件准备训练数据...")
        csv_file = Path('data/emotion_dataset.csv')
        if not csv_file.exists():
            logger.error("❌ 找不到CSV数据集文件: data/emotion_dataset.csv")
            return
            
        # 初始化数据准备器
        data_prep = DataPreparation(cfg)
        
        # 直接从CSV准备数据
        train_data, test_data = data_prep.prepare_data_from_csv(str(csv_file), train_ratio=0.8)
        
        # 保存为JSON格式供训练使用
        data_prep.save_data(train_data, test_data, 'data')
        
        logger.info(f"✅ 数据准备完成!")
        logger.info(f"📊 训练集: {len(train_data)} 样本")
        logger.info(f"📊 测试集: {len(test_data)} 样本")
        
        # 步骤2: 开始训练
        logger.info("🤖 开始训练模型...")
        
        pipeline = TrainingPipeline(cfg)
        results = pipeline.run_full_training(
            train_data_path='data/train_data.json',
            test_data_path='data/test_data.json'
        )
        
        logger.info("🎉 训练完成！")
        logger.info(f"📊 最终结果:")
        logger.info(f"   准确率: {results['evaluation_results']['tolerance_accuracy']:.1%}")
        logger.info(f"   F1分数: {results['evaluation_results']['f1_exact']:.3f}")
        
        # 保存结果
        results_file = Path('training_results_csv.json')
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 结果已保存到: {results_file}")
        
        # 给出改进建议
        accuracy = results['evaluation_results']['tolerance_accuracy']
        if accuracy < 0.5:
            logger.warning("⚠️  准确率较低，建议:")
            logger.warning("   1. 检查数据标签的准确性")
            logger.warning("   2. 增加更多训练数据")
            logger.warning("   3. 调整模型超参数")
        elif accuracy < 0.7:
            logger.info("💡 准确率中等，可以考虑:")
            logger.info("   1. 进一步调整超参数")
            logger.info("   2. 增加训练轮数")
        else:
            logger.info("🎉 准确率良好！模型可以投入使用")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ 训练过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise

def main():
    """主函数"""
    return run_csv_training()

if __name__ == "__main__":
    main()