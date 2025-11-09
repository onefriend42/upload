"""
情感分类器模块
基于chinese-roberta-wwm-ext实现16类情感分类
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers import BertTokenizer, BertModel, BertConfig
from transformers import TrainingArguments, Trainer
from typing import Dict, List, Tuple, Optional
import json
import logging
from pathlib import Path
import os

from config import *

# 设置日志
logger = logging.getLogger(__name__)

class EmotionClassifier(nn.Module):
    """
    情感分类器
    基于chinese-roberta-wwm-ext的16类情感分类模型
    """
    
    def __init__(self, num_classes: int = 16, dropout_rate: float = 0.3):
        super(EmotionClassifier, self).__init__()
        
        try:
            # 加载预训练模型
            local_model_path = str(Path(__file__).parent / 'pre_model/chinese-bert-wwm-ext')
            if os.path.exists(local_model_path):
                logger.info(f"✅ 加载预训练模型: {local_model_path}")
                config = BertConfig.from_pretrained(local_model_path)
                self.bert = BertModel.from_pretrained(local_model_path, config=config)
                logger.info("✅ 预训练模型加载成功")
            else:
                logger.error(f"❌ 预训练模型路径不存在: {local_model_path}")
                raise ValueError("需要预训练模型")
            
            # 冻结部分BERT层
            for param in self.bert.embeddings.parameters():
                param.requires_grad = False
            # 只训练最后4层，其他层冻结
            for i, layer in enumerate(self.bert.encoder.layer):
                if i < 8:  # 冻结前8层
                    for param in layer.parameters():
                        param.requires_grad = False
            
            # 获取隐藏层大小
            hidden_size = self.bert.config.hidden_size
            
            # 简单的分类头 - 与训练时的结构保持一致
            self.classifier = nn.Sequential(
                nn.Linear(hidden_size, hidden_size // 2),
                nn.ReLU(),
                nn.Dropout(dropout_rate),
                nn.Linear(hidden_size // 2, hidden_size // 4),
                nn.ReLU(),
                nn.Dropout(dropout_rate),
                nn.Linear(hidden_size // 4, num_classes)
            )
            
            # 初始化权重
            self._init_weights()
            
        except Exception as e:
            logger.error(f"❌ 模型初始化失败: {e}")
            raise
        
        self.num_classes = num_classes
        self.dropout_rate = dropout_rate
    
    def _init_weights(self):
        """初始化权重"""
        for module in self.classifier.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
    
    def forward(self, input_ids, attention_mask=None, token_type_ids=None, labels=None):
        """前向传播"""
        # BERT编码
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask,
            token_type_ids=token_type_ids
        )
        
        # 使用[CLS] token的表示
        pooled_output = outputs.last_hidden_state[:, 0]
        
        # 分类预测
        logits = self.classifier(pooled_output)
        
        if labels is not None:
            loss_fct = nn.CrossEntropyLoss()
            loss = loss_fct(logits.view(-1, self.num_classes), labels.view(-1))
            return {"loss": loss, "logits": logits}
        
        return logits

class EmotionDataset(torch.utils.data.Dataset):
    """
    情感数据集
    """
    
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_length: int = 128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
        
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = self.texts[idx]
        label = self.labels[idx]
        
        # 文本编码
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

class EmotionClassifierTrainer:
    """
    情感分类器训练器
    """
    
    def __init__(self, model_config: Dict = None):
        self.model_config = model_config or MODEL_CONFIG
        self.tokenizer = BertTokenizer.from_pretrained(self.model_config["classifier_model"])
        self.emotion_categories = self._load_emotion_categories()
        
        # 情感类别映射
        self.label_to_emotion = {i: category["category_name"] 
                               for i, category in enumerate(self.emotion_categories["emotion_categories"])}
        self.emotion_to_label = {v: k for k, v in self.label_to_emotion.items()}
        
        logger.info(f"初始化情感分类器训练器，类别数量: {len(self.label_to_emotion)}")
        
    def _load_emotion_categories(self) -> Dict:
        """加载情感类别定义"""
        with open(DATA_FILES["emotion_categories"], 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def prepare_training_data(self, training_data: List[Dict]) -> Tuple[List[str], List[int]]:
        """
        准备训练数据
        
        Args:
            training_data: 训练数据列表
            
        Returns:
            texts: 文本列表
            labels: 标签列表
        """
        texts = []
        labels = []
        
        for sample in training_data:
            text = sample["text"]
            emotion_category = sample["emotion_category"]
            
            # 转换为标签
            if emotion_category in self.emotion_to_label:
                label = self.emotion_to_label[emotion_category]
                texts.append(text)
                labels.append(label)
            else:
                logger.warning(f"未知的情感类别: {emotion_category}")
        
        logger.info(f"准备训练数据完成，样本数量: {len(texts)}")
        return texts, labels
    
    def train(self, training_data: List[Dict], validation_data: Optional[List[Dict]] = None):
        """
        训练模型
        
        Args:
            training_data: 训练数据
            validation_data: 验证数据（可选）
        """
        # 准备数据
        train_texts, train_labels = self.prepare_training_data(training_data)
        
        # 创建数据集
        train_dataset = EmotionDataset(
            train_texts, train_labels, self.tokenizer, self.model_config["max_length"]
        )
        
        # 验证数据集
        eval_dataset = None
        if validation_data:
            val_texts, val_labels = self.prepare_training_data(validation_data)
            eval_dataset = EmotionDataset(
                val_texts, val_labels, self.tokenizer, self.model_config["max_length"]
            )
        
        # 创建模型
        model = EmotionClassifier(num_classes=len(self.label_to_emotion))
        
        # 训练参数
        training_args = TrainingArguments(
            output_dir=str(MODELS_DIR / "emotion_classifier"),
            num_train_epochs=self.model_config["num_epochs"],
            per_device_train_batch_size=self.model_config["batch_size"],
            per_device_eval_batch_size=self.model_config["batch_size"],
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir=str(LOGS_DIR),
            logging_steps=100,
            eval_strategy="epoch" if eval_dataset else "no",
            save_strategy="epoch",
            save_total_limit=3,
            load_best_model_at_end=True if eval_dataset else False,
            metric_for_best_model="eval_loss" if eval_dataset else None,
            learning_rate=self.model_config["learning_rate"],
            report_to=None,  # 禁用wandb
        )
        
        # 创建训练器
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            tokenizer=self.tokenizer,
        )
        
        # 开始训练
        logger.info("开始训练情感分类器...")
        trainer.train()
        
        # 保存模型
        model_path = MODELS_DIR / "emotion_classifier_final"
        trainer.save_model(str(model_path))
        self.tokenizer.save_pretrained(str(model_path))
        
        # 保存标签映射
        label_mapping = {
            "label_to_emotion": self.label_to_emotion,
            "emotion_to_label": self.emotion_to_label
        }
        with open(model_path / "label_mapping.json", 'w', encoding='utf-8') as f:
            json.dump(label_mapping, f, ensure_ascii=False, indent=2)
        
        logger.info(f"模型训练完成，保存到: {model_path}")
        
        return model, trainer

class EmotionClassifierPredictor:
    """
    情感分类器预测器
    """
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or str(MODELS_DIR / "emotion_classifier_final")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 加载模型和tokenizer
        self.model = self._load_model()
        self.tokenizer = BertTokenizer.from_pretrained(self.model_path)
        
        # 加载标签映射
        self.label_mapping = self._load_label_mapping()
        
        logger.info(f"情感分类器预测器初始化完成，设备: {self.device}")
    
    def _load_model(self) -> EmotionClassifier:
        """加载模型"""
        model = EmotionClassifier(num_classes=16)
        
        # 尝试加载safetensors格式（新版本默认）
        safetensors_file = Path(self.model_path) / "model.safetensors"
        pytorch_file = Path(self.model_path) / "pytorch_model.bin"
        
        if safetensors_file.exists():
            from safetensors.torch import load_file
            state_dict = load_file(safetensors_file)
            model.load_state_dict(state_dict)
            logger.info(f"从 {safetensors_file} 加载模型权重")
        elif pytorch_file.exists():
            state_dict = torch.load(pytorch_file, map_location=self.device)
            model.load_state_dict(state_dict)
            logger.info(f"从 {pytorch_file} 加载模型权重")
        else:
            logger.warning("未找到预训练模型，使用随机初始化")
        
        model.to(self.device)
        model.eval()
        return model
    
    def _load_label_mapping(self) -> Dict:
        """加载标签映射"""
        mapping_file = Path(self.model_path) / "label_mapping.json"
        if mapping_file.exists():
            with open(mapping_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 默认映射
            return {
                "label_to_emotion": {str(i): cat for i, cat in enumerate(EMOTION_CATEGORIES)},
                "emotion_to_label": {cat: i for i, cat in enumerate(EMOTION_CATEGORIES)}
            }
    
    def predict(self, text: str) -> Dict:
        """
        单个文本预测
        
        Args:
            text: 输入文本
            
        Returns:
            prediction: 预测结果
        """
        # 文本编码
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=MODEL_CONFIG["max_length"],
            return_tensors='pt'
        )
        
        # 移动到设备
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        # 预测
        with torch.no_grad():
            logits = self.model(input_ids, attention_mask)
            probs = F.softmax(logits, dim=-1)
            
            predicted_class = torch.argmax(probs, dim=-1).item()
            max_prob = torch.max(probs, dim=-1)[0].item()
            confidence_score = max_prob  # 使用最高概率作为置信度
        
        # 转换为情感类别名称
        emotion_category = self.label_mapping["label_to_emotion"][str(predicted_class)]
        
        return {
            "text": text,
            "emotion_category": emotion_category,
            "predicted_class": predicted_class,
            "probability": max_prob,
            "confidence": confidence_score,
            "all_probabilities": {
                self.label_mapping["label_to_emotion"][str(j)]: probs[0][j].item()
                for j in range(len(self.label_mapping["label_to_emotion"]))
            }
        }
    
    def predict_batch(self, texts: List[str]) -> List[Dict]:
        """
        批量预测
        
        Args:
            texts: 文本列表
            
        Returns:
            predictions: 预测结果列表
        """
        predictions = []
        
        # 批量编码
        encodings = self.tokenizer(
            texts,
            truncation=True,
            padding='max_length',
            max_length=MODEL_CONFIG["max_length"],
            return_tensors='pt'
        )
        
        # 移动到设备
        input_ids = encodings['input_ids'].to(self.device)
        attention_mask = encodings['attention_mask'].to(self.device)
        
        # 批量预测
        with torch.no_grad():
            logits = self.model(input_ids, attention_mask)
            probs = F.softmax(logits, dim=-1)
            
            predicted_classes = torch.argmax(probs, dim=-1)
            max_probs = torch.max(probs, dim=-1)[0]
            
            # 使用最高概率作为置信度
            confidence = max_probs
        
        # 处理结果
        for i, text in enumerate(texts):
            predicted_class = predicted_classes[i].item()
            max_prob = max_probs[i].item()
            confidence_score = confidence[i].item()
            
            emotion_category = self.label_mapping["label_to_emotion"][str(predicted_class)]
            
            predictions.append({
                "text": text,
                "emotion_category": emotion_category,
                "predicted_class": predicted_class,
                "probability": max_prob,
                "confidence": confidence_score,
                "all_probabilities": {
                    self.label_mapping["label_to_emotion"][str(j)]: probs[i][j].item()
                    for j in range(len(self.label_mapping["label_to_emotion"]))
                }
            })
        
        return predictions 