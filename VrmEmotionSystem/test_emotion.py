#!/usr/bin/env python3
"""
交互式情感测试脚本
用于测试训练好的模型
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

class EmotionTester:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.tokenizer = None
        self.intensity_levels = ["轻度", "中度", "重度", "极度"]
        
        # 加载情感类别
        with open('emotion_categories.json', 'r', encoding='utf-8') as f:
            categories_data = json.load(f)
            self.emotion_categories = [cat["category_name"] for cat in categories_data["emotion_categories"]]
        
        # 加载VRM参数映射
        with open('vrm_parameters.json', 'r', encoding='utf-8') as f:
            self.vrm_params = json.load(f)
            
        logger.info(f"✅ 加载了 {len(self.emotion_categories)} 个情感类别")
    
    def load_model(self):
        """加载模型和tokenizer"""
        try:
            logger.info("🔄 加载模型...")
            
            # 加载tokenizer
            tokenizer_path = './pre_model/chinese-bert-wwm-ext'
            self.tokenizer = BertTokenizer.from_pretrained(tokenizer_path)
            
            # 加载模型
            self.model = EmotionClassifier(num_classes=len(self.emotion_categories))
            model_path = Path('models/emotion_classifier.pt')
            if not model_path.exists():
                raise FileNotFoundError("找不到模型文件！请先训练模型。")
            
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("✅ 模型加载成功！")
            return True
            
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            return False
    
    def predict(self, text: str):
        """预测单个文本的情感"""
        if not self.model or not self.tokenizer:
            logger.error("❌ 请先加载模型！")
            return None
        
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
                print(predicted_class, confidence)
                
                # 获取次要预测结果用于参考
                second_class = top_indices[0][1].item()
                second_confidence = top_probs[0][1].item()
                print(second_class, second_confidence)
                
                # 如果最高置信度不够明显，考虑降低强度
                confidence_diff = confidence - second_confidence
                if confidence_diff < 0.3:  # 如果最高置信度与次高置信度差距小于0.3
                    confidence = confidence * 0.8  # 降低置信度
            
            # 获取情感类别
            emotion_category = self.emotion_categories[predicted_class]
            second_emotion = self.emotion_categories[second_class]
            
            # 根据置信度和文本特征确定强度
            intensity_level = self._get_intensity_level(text, confidence)
            
            # 获取VRM参数
            vrm_params = self._get_vrm_params(emotion_category, intensity_level)
            
            result = {
                "text": text,
                "emotion": emotion_category,
                "intensity": intensity_level,
                "confidence": confidence,
                "vrm_params": vrm_params,
                "details": {
                    "top_emotions": [
                        {"emotion": self.emotion_categories[idx.item()], 
                         "confidence": prob.item()} 
                        for idx, prob in zip(top_indices[0], top_probs[0])
                    ]
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 预测失败: {e}")
            return None
    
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

def main():
    """主函数"""
    tester = EmotionTester()
    
    # 加载模型
    if not tester.load_model():
        return
    
    logger.info("\n🎯 情感测试系统已启动！")
    logger.info("📝 支持的情感类别:")
    for i, category in enumerate(tester.emotion_categories, 1):
        logger.info(f"   {i}. {category}")
    
    # 交互式测试
    while True:
        print("\n" + "="*50)
        text = input("请输入要测试的文本（输入 'q' 退出）: ").strip()
        
        if text.lower() == 'q':
            break
        
        if not text:
            logger.warning("⚠️ 请输入有效的文本！")
            continue
        
        # 预测
        result = tester.predict(text)
        if result:
            print("\n📊 预测结果:")
            print(f"文本: {result['text']}")
            print(f"情感类别: {result['emotion']}")
            print(f"情感强度: {result['intensity']}")
            print(f"置信度: {result['confidence']:.2%}")
            
            print("\n🔍 详细预测结果:")
            for i, pred in enumerate(result['details']['top_emotions'], 1):
                print(f"   {i}. {pred['emotion']}: {pred['confidence']:.2%}")
            
            if result['vrm_params']:
                print("\nVRM参数:")
                for key, value in result['vrm_params'].items():
                    print(f"   {key}: {value}")
    
    logger.info("\n👋 感谢使用！再见！")

if __name__ == "__main__":
    main() 