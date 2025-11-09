"""
VRM情感分类系统配置文件
"""

import os
from pathlib import Path

# 基础路径配置
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

# 创建必要的目录
for dir_path in [DATA_DIR, MODELS_DIR]:
    dir_path.mkdir(exist_ok=True)

# VRM参数配置
VRM_PARAMS = ["anger", "happy", "sad", "relaxed", "Surprised", "Neutral"]
VRM_DIMENSIONS = len(VRM_PARAMS)

# 情感类别配置
EMOTION_CATEGORIES = [
    "开心类", "悲伤类", "愤怒类", "惊讶类", 
    "平静类", "困惑类", "厌恶类", "期待类",
    "恐惧类", "羞愧类", "自豪类", "忧虑类",
    "感激类", "孤独类", "委屈类", "忏悔类"
]

# 强度级别配置
INTENSITY_LEVELS = ["轻度", "中度", "重度", "极度"]

# 模型配置
MODEL_CONFIG = {
    "classifier_model": "./pre_model/chinese-bert-wwm-ext",
    "max_length": 128,
    "batch_size": 8,  # 减小批次大小，提高稳定性
    "learning_rate": 1e-5,  # 降低学习率
    "num_epochs": 50,  # 增加训练轮数
    "warmup_ratio": 0.1,
    "weight_decay": 0.01,
    "dropout_rate": 0.2,  # 降低dropout
    "gradient_clip": 1.0,
    "early_stopping_patience": 5,  # 增加早停耐心
    "save_steps": 100,
    "eval_steps": 100,
    "logging_steps": 20,
    "scheduler": "cosine",  # 使用余弦退火
    "label_smoothing": 0.1,
    "class_weights": True,  # 启用类别权重
    "focal_loss": True,  # 使用focal loss处理不平衡数据
}

# 相似度匹配配置
SIMILARITY_CONFIG = {
    "threshold": 0.7,  # 相似度阈值
    "top_k": 3,        # 返回top-k个最相似的词
    "use_cache": True,  # 是否使用缓存
    "cache_size": 10000,  # 缓存大小
}

# 数据文件路径
DATA_FILES = {
    "emotion_categories": BASE_DIR / "emotion_categories.json",
    "vrm_parameters": BASE_DIR / "vrm_parameters.json",
    "word_library": BASE_DIR / "word_library.json",
}

# 模型文件路径
MODEL_FILES = {
    "classifier": MODELS_DIR / "emotion_classifier.pth",
    "tokenizer": MODELS_DIR / "tokenizer",
    "embedding_model": MODELS_DIR / "embedding_model",
    "config": MODELS_DIR / "model_config.json",
} 