#!/usr/bin/env python3
"""
情感分析API
提供情感分析和VRM参数转换的API接口
"""

import torch
import logging
from pathlib import Path
from emotion_classifier import EmotionClassifier
from transformers import BertTokenizer
import json

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

class EmotionAPI:
    _instance = None
    
    def __new__(cls):
        # 单例模式，确保只创建一个实例
        if cls._instance is None:
            cls._instance = super(EmotionAPI, cls).__new__(cls)
            cls._instance.initialized = False
        return cls._instance
    
    def __init__(self):
        # 只初始化一次
        if self.initialized:
            return
            
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.tokenizer = None
        self.intensity_levels = ["轻度", "中度", "重度", "极度"]
        
        # 获取当前文件所在目录
        self.base_dir = Path(__file__).parent
        
        # 加载情感类别
        categories_path = self.base_dir / 'emotion_categories.json'
        with open(categories_path, 'r', encoding='utf-8') as f:
            categories_data = json.load(f)
            self.emotion_categories = [cat["category_name"] for cat in categories_data["emotion_categories"]]
        
        # 加载VRM参数映射
        vrm_params_path = self.base_dir / 'vrm_parameters.json'
        with open(vrm_params_path, 'r', encoding='utf-8') as f:
            self.vrm_params = json.load(f)
        
        self.initialized = True
        logger.info(f"✅ 情感分析API初始化完成，支持{len(self.emotion_categories)}个情感类别")
    
    def initialize_model(self):
        """初始化模型和tokenizer"""
        try:
            if self.model is not None:
                return True
                
            logger.info("🔄 加载模型...")
            
            # 加载tokenizer
            tokenizer_path = self.base_dir / 'pre_model/chinese-bert-wwm-ext'
            self.tokenizer = BertTokenizer.from_pretrained(str(tokenizer_path))
            
            # 加载模型
            self.model = EmotionClassifier(num_classes=len(self.emotion_categories))
            model_path = self.base_dir / 'models/emotion_classifier.pt'
            
            if not model_path.exists():
                raise FileNotFoundError(f"找不到模型文件: {model_path}")
            
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("✅ 模型加载成功")
            return True
            
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            return False
    
    def _get_intensity_level(self, text: str, confidence: float) -> str:
        """根据文本内容和置信度确定强度级别"""
        # 定义一些强度词
        extreme_words = ["极其", "非常", "特别", "超级", "太", "好", "很", "特别"]
        strong_words = ["很", "真的", "好", "太"]
        moderate_words = ["比较", "有点", "稍微", "略"]
        
        # 检查文本中是否包含强度词
        has_extreme = any(word in text for word in extreme_words)
        has_strong = any(word in text for word in strong_words)
        has_moderate = any(word in text for word in moderate_words)
        
        # 根据文本特征和置信度综合判断
        if has_extreme and confidence > 0.9:
            return "极度"
        elif has_strong and confidence > 0.8:
            return "重度"
        elif has_moderate or confidence > 0.6:
            return "中度"
        else:
            return "轻度"
    
    def _get_vrm_params(self, emotion: str, intensity: str) -> dict:
        """获取对应的VRM参数"""
        try:
            params = self.vrm_params["vrm_parameter_mapping"][emotion][intensity]
            return params
        except KeyError:
            logger.warning(f"⚠️ 找不到对应的VRM参数: {emotion}-{intensity}")
            return {}
    
    def analyze_text(self, text: str):
        """分析文本的情感并返回结果"""
        if not self.initialize_model():
            raise RuntimeError("模型初始化失败")
        
        try:
            # 对文本进行编码
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=128,
                padding=True
            ).to(self.device)
            
            # 预测
            with torch.no_grad():
                outputs = self.model(**inputs)
                probabilities = torch.softmax(outputs, dim=1)
                
                # 获取top-3的预测结果
                top_probs, top_indices = torch.topk(probabilities, k=3, dim=1)
                
                # 获取最可能的类别
                predicted_class = top_indices[0][0].item()
                confidence = top_probs[0][0].item()
                
                # 获取次要预测结果
                second_class = top_indices[0][1].item()
                second_confidence = top_probs[0][1].item()
                
                # 如果最高置信度不够明显，降低强度
                confidence_diff = confidence - second_confidence
                if confidence_diff < 0.3:
                    confidence = confidence * 0.8
            
            # 获取情感类别
            emotion_category = self.emotion_categories[predicted_class]
            
            # 确定强度
            intensity_level = self._get_intensity_level(text, confidence)
            
            # 获取VRM参数
            vrm_params = self._get_vrm_params(emotion_category, intensity_level)
            
            # 构建结果
            result = {
                "text": text,
                "emotion": emotion_category,
                "intensity": intensity_level,
                "confidence": confidence,
                "vrm_params": vrm_params.get("vrm_params", {}),
                "details": {
                    "top_emotions": [
                        {
                            "emotion": self.emotion_categories[idx.item()],
                            "confidence": prob.item()
                        }
                        for idx, prob in zip(top_indices[0], top_probs[0])
                    ]
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 分析失败: {e}")
            raise

# 创建全局实例
emotion_api = EmotionAPI()

def initialize_emotion_api():
    """初始化API（在服务器启动时调用）"""
    return emotion_api.initialize_model()

def analyze_emotion(text: str):
    """分析文本情感（供server.py调用）"""
    try:
        return emotion_api.analyze_text(text)
    except Exception as e:
        logger.error(f"分析文本时出错: {e}")
        return None

# 测试代码
if __name__ == "__main__":
    # 初始化
    if initialize_emotion_api():
        # 测试几个样例
        test_texts = [
            "今天心情特别好",
            "有点难过",
            "非常生气",
            "还不错"
        ]
        
        for text in test_texts:
            print("\n" + "="*50)
            print(f"测试文本: {text}")
            result = analyze_emotion(text)
            if result:
                print(f"\n情感类别: {result['emotion']}")
                print(f"情感强度: {result['intensity']}")
                print(f"置信度: {result['confidence']:.2%}")
                print("\nVRM参数:")
                for param, value in result['vrm_params'].items():
                    print(f"  {param}: {value}")
                print("\n详细预测结果:")
                for pred in result['details']['top_emotions']:
                    print(f"  {pred['emotion']}: {pred['confidence']:.2%}")
    else:
        print("❌ API初始化失败")