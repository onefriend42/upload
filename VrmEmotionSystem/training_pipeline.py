"""
训练流程模块
端到端的VRM情感映射系统训练
"""

import json
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
from datetime import datetime
import torch
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from transformers import TrainingArguments, Trainer

from config import *
from data_preparation import DataPreparation
from emotion_classifier import EmotionClassifierTrainer, EmotionClassifierPredictor, EmotionDataset

# 设置日志
logger = logging.getLogger(__name__)

class TrainingPipeline:
    def __init__(self, config):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    def run_full_training(self, train_data_path, test_data_path):
        """运行完整的训练流程"""
        # 加载数据
        with open(train_data_path, 'r', encoding='utf-8') as f:
            train_data = json.load(f)
        with open(test_data_path, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
            
        # 训练分类器
        classifier = self.train_emotion_classifier(train_data, test_data)
        
        # 保存模型
        model_path = os.path.join('models', 'emotion_classifier.pt')
        os.makedirs('models', exist_ok=True)
        torch.save(classifier.state_dict(), model_path)
        
        # 评估模型
        evaluation_results = self.evaluate_model_with_tolerance(classifier, test_data)
        
        return {
            'model_path': model_path,
            'evaluation_results': evaluation_results
        }
    
    def _parse_label(self, label_id):
        """解析标签ID为类别和强度"""
    # 16个类别，每个类别4个强度级别
        category_id = label_id // 4
        intensity_id = label_id % 4
        return category_id, intensity_id

    def _calculate_tolerance_accuracy(self, true_categories, pred_categories, 
                                true_intensities, pred_intensities):
        """计算容错准确率"""
        correct = 0
        total = len(true_categories)
    
        for i in range(total):
            # 类别必须完全匹配
            if true_categories[i] != pred_categories[i]:
                continue
                
            # 强度允许±1的偏差
            intensity_diff = abs(true_intensities[i] - pred_intensities[i])
            if intensity_diff <= 1:
                correct += 1
    
        return correct / total if total > 0 else 0

    def evaluate_model_with_tolerance(self, model, test_data):
        """改进的模型评估 - 支持相邻强度级别容错"""
        from transformers import BertTokenizer
        import numpy as np
        
        model.eval()
        tokenizer = BertTokenizer.from_pretrained(self.config.MODEL_CONFIG["classifier_model"])
        
        predictions = []
        labels = []
        category_predictions = []
        category_labels = []
        intensity_predictions = []
        intensity_labels = []
        
        with torch.no_grad():
            for sample in test_data:
                # 编码输入文本
                encoding = tokenizer(
                    sample['text'],
                    truncation=True,
                    padding='max_length',
                    max_length=128,
                    return_tensors='pt'
                ).to(self.device)
                
                # 前向传播
                outputs = model(
                    input_ids=encoding['input_ids'],
                    attention_mask=encoding['attention_mask']
                )
                
                # 获取预测结果
                predicted_label = torch.argmax(outputs, dim=1).item()
                predictions.append(predicted_label)
                labels.append(sample['label'])
                
                # 解析类别和强度
                pred_category, pred_intensity = self._parse_label(predicted_label)
                true_category, true_intensity = self._parse_label(sample['label'])
                
                category_predictions.append(pred_category)
                category_labels.append(true_category)
                intensity_predictions.append(pred_intensity)
                intensity_labels.append(true_intensity)
        
        # 计算各种准确率
        exact_accuracy = accuracy_score(labels, predictions)
        category_accuracy = accuracy_score(category_labels, category_predictions)
        
        # 计算容错准确率（相邻强度级别算正确）
        tolerance_accuracy = self._calculate_tolerance_accuracy(
            category_labels, category_predictions, 
            intensity_labels, intensity_predictions
        )
        
        # 计算F1分数
        f1_exact = f1_score(labels, predictions, average='weighted')
        f1_category = f1_score(category_labels, category_predictions, average='weighted')
        
        return {
            'exact_accuracy': exact_accuracy,
            'category_accuracy': category_accuracy,
            'tolerance_accuracy': tolerance_accuracy,
            'f1_exact': f1_exact,
            'f1_category': f1_category,
            'predictions': predictions,
            'labels': labels
        }

    def train_emotion_classifier(self, train_data, test_data):
        """训练情感分类器"""
        from emotion_classifier import EmotionClassifier
        from transformers import BertTokenizer, BertConfig
        import torch
        import os
        
        # 检查预训练模型路径
        pretrained_path = './pre_model/chinese-bert-wwm-ext'
        if os.path.exists(pretrained_path):
            logger.info(f"✅ 使用本地预训练模型: {pretrained_path}")
            try:
                model = EmotionClassifier(
                    num_classes=len(self.config.EMOTION_CATEGORIES),
                    dropout_rate=self.config.MODEL_CONFIG.get("dropout_rate", 0.3)
                ).to(self.device)
                
                # 加载本地tokenizer
                tokenizer = BertTokenizer.from_pretrained(pretrained_path)
            except Exception as e:
                logger.error(f"❌ 加载本地模型失败: {e}")
                raise
        else:
            logger.error("❌ 预训练模型未找到！")
            logger.info("💡 请先运行: python download_model.py")
            raise ValueError("需要先下载预训练模型")
        
        # 准备训练数据
        train_texts = [item['text'] for item in train_data]
        train_labels = [item['label'] for item in train_data]
        test_texts = [item['text'] for item in test_data]
        test_labels = [item['label'] for item in test_data]
        
        # 设置训练参数
        training_args = TrainingArguments(
            output_dir='./results',
            num_train_epochs=self.config.MODEL_CONFIG["num_epochs"],
            per_device_train_batch_size=self.config.MODEL_CONFIG["batch_size"],
            per_device_eval_batch_size=self.config.MODEL_CONFIG["batch_size"],
            learning_rate=self.config.MODEL_CONFIG["learning_rate"],
            warmup_steps=self.config.MODEL_CONFIG.get("warmup_steps", 100),
            weight_decay=self.config.MODEL_CONFIG.get("weight_decay", 0.01),
            logging_dir='./logs',
            logging_steps=self.config.MODEL_CONFIG.get("logging_steps", 10),
            save_steps=1000,
            eval_steps=1000,
            report_to=[],  # 禁用所有报告工具，包括wandb
            dataloader_num_workers=0  # Windows系统设为0避免多进程问题
        )
        
        # 准备数据集
        train_dataset = EmotionDataset(train_texts, train_labels, tokenizer)
        eval_dataset = EmotionDataset(test_texts, test_labels, tokenizer)
        
        # 训练模型
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset
        )
        
        trainer.train()
        return model

    # ... existing code ...




# ... existing code ...

if __name__ == "__main__":
    pass 