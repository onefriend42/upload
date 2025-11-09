"""
数据准备脚本
用于生成分类训练数据和相关的辅助工具函数
"""

import json
import random
import pandas as pd
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import jieba
import numpy as np
import logging
from sklearn.model_selection import train_test_split
from config import *

# 设置日志
logger = logging.getLogger(__name__)

class DataPreparation:
    """数据准备类"""
    
    def __init__(self, config):
        self.config = config
        self.label_mapping = self._load_label_mapping()

    def _load_emotion_categories(self) -> Dict:
        """加载情感类别定义"""
        with open(DATA_FILES["emotion_categories"], 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_word_library(self) -> Dict:
        """加载词语库"""
        with open(DATA_FILES["word_library"], 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_vrm_parameters(self) -> Dict:
        """加载VRM参数映射"""
        with open(DATA_FILES["vrm_parameters"], 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def generate_basic_samples(self, samples_per_level: int = 100) -> List[Dict]:
        """
        生成基础训练样本
        
        Args:
            samples_per_level: 每个强度级别生成的样本数
            
        Returns:
            训练样本列表
        """
        samples = []
        
        for category_info in self.emotion_categories["emotion_categories"]:
            category_name = category_info["category_name"]
            
            for level_info in category_info["intensity_levels"]:
                level_name = level_info["level_name"]
                representative_words = level_info["representative_words"]
                
                # 从词语库获取扩展词汇
                if category_name in self.word_library["word_library"]:
                    level_words = self.word_library["word_library"][category_name][level_name]
                    all_words = (
                        level_words["primary_words"] + 
                        level_words["synonyms"] + 
                        level_words["expressions"]
                    )
                else:
                    all_words = representative_words
                
                # 生成样本
                for _ in range(samples_per_level):
                    sample = self._generate_single_sample(
                        category_name, level_name, all_words
                    )
                    samples.append(sample)
        
        return samples
    
    def _generate_single_sample(self, category: str, level: str, words: List[str]) -> Dict:
        """生成单个训练样本"""
        # 随机选择词汇
        base_word = random.choice(words)
        
        # 生成不同的句子模式
        patterns = [
            "我{word}",
            "感到{word}",
            "心情{word}",
            "今天{word}",
            "现在{word}",
            "我觉得{word}",
            "我的心情{word}",
            "我感觉{word}",
            "这让我{word}",
            "我很{word}",
            "我有点{word}",
            "我非常{word}",
            "我特别{word}",
            "我超级{word}",
            "我极其{word}",
            "我真的{word}",
            "我实在{word}",
            "我确实{word}",
            "我就是{word}",
            "我好{word}",
            "我太{word}了",
            "我{word}极了",
            "我{word}死了",
            "我{word}得不行",
            "我{word}得很",
            "真是{word}",
            "好{word}",
            "太{word}了",
            "{word}极了",
            "{word}死了",
            "{word}得不行",
            "{word}得很",
            "感觉{word}",
            "觉得{word}",
            "显得{word}",
            "看起来{word}",
            "听起来{word}",
            "让人{word}",
            "使人{word}",
            "令人{word}",
            "十分{word}",
            "相当{word}",
            "比较{word}",
            "挺{word}",
            "蛮{word}",
            "还{word}",
            "有点{word}",
            "稍微{word}",
            "略微{word}",
            "一点{word}",
            "些许{word}",
            "完全{word}",
            "彻底{word}",
            "绝对{word}",
            "极度{word}",
            "终极{word}"
        ]
        
        # 随机选择模式
        pattern = random.choice(patterns)
        text = pattern.format(word=base_word)
        
        return {
            "text": text,
            "emotion_category": category,
            "intensity_level": level,
            "category_id": self._get_category_id(category),
            "level_id": self._get_level_id(category, level),
            "intensity_score": self._get_intensity_score(category, level),
            "source": "generated_basic",
            "timestamp": datetime.now().isoformat()
        }
    
    def _get_category_id(self, category_name: str) -> str:
        """获取类别ID"""
        for category_info in self.emotion_categories["emotion_categories"]:
            if category_info["category_name"] == category_name:
                return category_info["category_id"]
        return "unknown"
    
    def _get_level_id(self, category_name: str, level_name: str) -> str:
        """获取级别ID"""
        for category_info in self.emotion_categories["emotion_categories"]:
            if category_info["category_name"] == category_name:
                for level_info in category_info["intensity_levels"]:
                    if level_info["level_name"] == level_name:
                        return level_info["level_id"]
        return "unknown"
    
    def _get_intensity_score(self, category_name: str, level_name: str) -> float:
        """获取强度分数"""
        for category_info in self.emotion_categories["emotion_categories"]:
            if category_info["category_name"] == category_name:
                for level_info in category_info["intensity_levels"]:
                    if level_info["level_name"] == level_name:
                        return level_info["intensity_score"]
        return 0.0
    
    def generate_contextual_samples(self, samples_per_level: int = 50) -> List[Dict]:
        """
        生成上下文相关的样本
        
        Args:
            samples_per_level: 每个强度级别生成的样本数
            
        Returns:
            上下文样本列表
        """
        samples = []
        
        # 上下文模板
        context_templates = [
            "今天的天气让我{emotion}",
            "看到这个消息我{emotion}",
            "想到这件事我就{emotion}",
            "听到这个消息我{emotion}",
            "遇到这种情况我{emotion}",
            "面对这个问题我{emotion}",
            "对于这个结果我{emotion}",
            "关于这件事我{emotion}",
            "考虑到这个情况我{emotion}",
            "基于这个原因我{emotion}",
            "由于这个因素我{emotion}",
            "因为这个事情我{emotion}",
            "经历了这些我{emotion}",
            "体验过这个我{emotion}",
            "尝试过这个我{emotion}",
            "参与了这个我{emotion}",
            "完成了这个我{emotion}",
            "实现了这个我{emotion}",
            "达到了这个我{emotion}",
            "获得了这个我{emotion}",
            "失去了这个我{emotion}",
            "错过了这个我{emotion}",
            "放弃了这个我{emotion}",
            "坚持了这个我{emotion}",
            "努力了这个我{emotion}",
            "尝试了这个我{emotion}",
            "学习了这个我{emotion}",
            "工作中我{emotion}",
            "学习中我{emotion}",
            "生活中我{emotion}",
            "关系中我{emotion}",
            "交流中我{emotion}",
            "合作中我{emotion}",
            "竞争中我{emotion}",
            "挑战中我{emotion}",
            "困难中我{emotion}",
            "成功中我{emotion}",
            "失败中我{emotion}",
            "变化中我{emotion}",
            "稳定中我{emotion}",
            "不确定中我{emotion}",
            "明确中我{emotion}",
            "复杂中我{emotion}",
            "简单中我{emotion}",
            "忙碌中我{emotion}",
            "闲暇中我{emotion}",
            "紧张中我{emotion}",
            "放松中我{emotion}",
            "压力中我{emotion}",
            "自由中我{emotion}"
        ]
        
        for category_info in self.emotion_categories["emotion_categories"]:
            category_name = category_info["category_name"]
            
            for level_info in category_info["intensity_levels"]:
                level_name = level_info["level_name"]
                representative_words = level_info["representative_words"]
                
                # 生成上下文样本
                for _ in range(samples_per_level):
                    template = random.choice(context_templates)
                    emotion_word = random.choice(representative_words)
                    text = template.format(emotion=emotion_word)
                    
                    sample = {
                        "text": text,
                        "emotion_category": category_name,
                        "intensity_level": level_name,
                        "category_id": self._get_category_id(category_name),
                        "level_id": self._get_level_id(category_name, level_name),
                        "intensity_score": self._get_intensity_score(category_name, level_name),
                        "source": "generated_contextual",
                        "timestamp": datetime.now().isoformat()
                    }
                    samples.append(sample)
        
        return samples
    
    def generate_modifier_samples(self, samples_per_level: int = 30) -> List[Dict]:
        """
        生成包含修饰词的样本
        
        Args:
            samples_per_level: 每个强度级别生成的样本数
            
        Returns:
            修饰词样本列表
        """
        samples = []
        
        for category_info in self.emotion_categories["emotion_categories"]:
            category_name = category_info["category_name"]
            
            for level_info in category_info["intensity_levels"]:
                level_name = level_info["level_name"]
                representative_words = level_info["representative_words"]
                
                # 从词语库获取修饰词
                if category_name in self.word_library["word_library"]:
                    level_words = self.word_library["word_library"][category_name][level_name]
                    modifiers = level_words.get("modifiers", [])
                    contexts = level_words.get("contexts", [])
                    
                    # 生成修饰词样本
                    for _ in range(samples_per_level):
                        if modifiers and random.random() < 0.7:  # 70%概率使用修饰词
                            modifier = random.choice(modifiers)
                            base_word = random.choice(representative_words)
                            text = f"{modifier}{base_word}"
                        elif contexts and random.random() < 0.5:  # 50%概率使用上下文
                            text = random.choice(contexts)
                        else:
                            text = f"我{random.choice(representative_words)}"
                        
                        sample = {
                            "text": text,
                            "emotion_category": category_name,
                            "intensity_level": level_name,
                            "category_id": self._get_category_id(category_name),
                            "level_id": self._get_level_id(category_name, level_name),
                            "intensity_score": self._get_intensity_score(category_name, level_name),
                            "source": "generated_modifier",
                            "timestamp": datetime.now().isoformat()
                        }
                        samples.append(sample)
        
        return samples
    
    def generate_dialogue_samples(self, samples_per_level: int = 50) -> List[Dict]:
        """
        生成对话形式的样本
        
        Args:
            samples_per_level: 每个强度级别生成的样本数
            
        Returns:
            对话样本列表
        """
        samples = []
        
        # 对话模板
        dialogue_templates = [
            "我现在{emotion}",
            "我感觉{emotion}",
            "我觉得{emotion}",
            "我真的{emotion}",
            "我有点{emotion}",
            "我很{emotion}",
            "我非常{emotion}",
            "我特别{emotion}",
            "我超级{emotion}",
            "我极其{emotion}",
            "我就是{emotion}",
            "我确实{emotion}",
            "我实在{emotion}",
            "我好{emotion}",
            "我太{emotion}了",
            "我{emotion}极了",
            "我{emotion}死了",
            "我{emotion}得不行",
            "我{emotion}得很",
            "让我{emotion}",
            "使我{emotion}",
            "令我{emotion}",
            "真{emotion}",
            "好{emotion}",
            "太{emotion}了",
            "{emotion}极了",
            "{emotion}死了",
            "{emotion}得不行",
            "{emotion}得很",
            "心情{emotion}",
            "情绪{emotion}",
            "感受{emotion}",
            "体验{emotion}",
            "经历{emotion}",
            "遇到{emotion}",
            "面对{emotion}",
            "处理{emotion}",
            "应对{emotion}",
            "解决{emotion}",
            "完成{emotion}",
            "实现{emotion}",
            "达到{emotion}",
            "获得{emotion}",
            "失去{emotion}",
            "错过{emotion}",
            "放弃{emotion}",
            "坚持{emotion}",
            "努力{emotion}",
            "尝试{emotion}",
            "学习{emotion}"
        ]
        
        for category_info in self.emotion_categories["emotion_categories"]:
            category_name = category_info["category_name"]
            
            for level_info in category_info["intensity_levels"]:
                level_name = level_info["level_name"]
                representative_words = level_info["representative_words"]
                
                # 生成对话样本
                for _ in range(samples_per_level):
                    template = random.choice(dialogue_templates)
                    emotion_word = random.choice(representative_words)
                    text = template.format(emotion=emotion_word)
                    
                    sample = {
                        "text": text,
                        "emotion_category": category_name,
                        "intensity_level": level_name,
                        "category_id": self._get_category_id(category_name),
                        "level_id": self._get_level_id(category_name, level_name),
                        "intensity_score": self._get_intensity_score(category_name, level_name),
                        "source": "generated_dialogue",
                        "timestamp": datetime.now().isoformat()
                    }
                    samples.append(sample)
        
        return samples
    
    def augment_samples(self, samples: List[Dict], augment_ratio: float = 0.2) -> List[Dict]:
        """
        数据增强
        
        Args:
            samples: 原始样本
            augment_ratio: 增强比例
            
        Returns:
            增强后的样本
        """
        augmented_samples = []
        num_augment = int(len(samples) * augment_ratio)
        
        for _ in range(num_augment):
            original_sample = random.choice(samples)
            augmented_sample = self._augment_single_sample(original_sample)
            if augmented_sample:
                augmented_samples.append(augmented_sample)
        
        return augmented_samples
    
    def apply_data_augmentation(self, samples: List[Dict], augment_ratio: float = 0.2) -> List[Dict]:
        """
        应用数据增强 - 包装方法，用于兼容training_pipeline
        
        Args:
            samples: 原始样本列表
            augment_ratio: 增强比例
            
        Returns:
            增强后的样本列表
        """
        return self.augment_samples(samples, augment_ratio)
    
    def _augment_single_sample(self, sample: Dict) -> Optional[Dict]:
        """单个样本增强"""
        text = sample["text"]
        augment_methods = ["synonym", "insert", "delete", "replace"]
        method = random.choice(augment_methods)
        
        if method == "synonym":
            # 同义词替换
            new_text = self._synonym_replacement(text)
        elif method == "insert":
            # 插入词汇
            new_text = self._random_insertion(text)
        elif method == "delete":
            # 删除词汇
            new_text = self._random_deletion(text)
        else:
            # 替换词汇
            new_text = self._random_replacement(text)
        
        if new_text and new_text != text:
            augmented_sample = sample.copy()
            augmented_sample["text"] = new_text
            augmented_sample["source"] = f"{sample['source']}_augmented"
            augmented_sample["timestamp"] = datetime.now().isoformat()
            return augmented_sample
        
        return None
    
    def _synonym_replacement(self, text: str) -> str:
        """同义词替换"""
        # 简化版同义词替换
        synonyms = {
            "我": ["我自己", "本人"],
            "很": ["非常", "特别", "十分", "相当"],
            "有点": ["稍微", "略微", "一点点"],
            "今天": ["现在", "此刻", "目前"],
            "心情": ["情绪", "感受", "心境"],
            "感觉": ["觉得", "感到", "体会"],
            "真的": ["确实", "实在", "的确"],
            "太": ["超级", "极其", "非常"],
            "好": ["挺", "蛮", "相当"]
        }
        
        words = list(jieba.cut(text))
        for i, word in enumerate(words):
            if word in synonyms and random.random() < 0.3:
                words[i] = random.choice(synonyms[word])
        
        return "".join(words)
    
    def _random_insertion(self, text: str) -> str:
        """随机插入"""
        insert_words = ["真的", "确实", "实在", "的确", "就是", "简直", "完全", "彻底"]
        words = list(jieba.cut(text))
        
        if len(words) > 1:
            insert_pos = random.randint(1, len(words))
            insert_word = random.choice(insert_words)
            words.insert(insert_pos, insert_word)
        
        return "".join(words)
    
    def _random_deletion(self, text: str) -> str:
        """随机删除"""
        words = list(jieba.cut(text))
        
        if len(words) > 2:
            delete_pos = random.randint(1, len(words) - 1)
            if words[delete_pos] in ["的", "了", "着", "过", "很", "太", "好", "真"]:
                words.pop(delete_pos)
        
        return "".join(words)
    
    def _random_replacement(self, text: str) -> str:
        """随机替换"""
        replacement_words = ["真", "好", "太", "很", "特别", "非常", "相当", "十分"]
        words = list(jieba.cut(text))
        
        for i, word in enumerate(words):
            if word in ["很", "太", "好", "真"] and random.random() < 0.3:
                words[i] = random.choice(replacement_words)
        
        return "".join(words)
    
    def prepare_training_data(self, 
                            basic_samples: int = 100,
                            contextual_samples: int = 50,
                            modifier_samples: int = 30,
                            augment_ratio: float = 0.2) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        准备完整的训练数据
        
        Args:
            basic_samples: 基础样本数量
            contextual_samples: 上下文样本数量
            modifier_samples: 修饰词样本数量
            augment_ratio: 增强比例
            
        Returns:
            训练集、验证集、测试集
        """
        print("🔄 开始生成训练数据...")
        
        # 生成各类样本
        print("📝 生成基础样本...")
        basic_data = self.generate_basic_samples(basic_samples)
        
        print("🌟 生成上下文样本...")
        contextual_data = self.generate_contextual_samples(contextual_samples)
        
        print("✨ 生成修饰词样本...")
        modifier_data = self.generate_modifier_samples(modifier_samples)
        
        # 合并所有样本
        all_samples = basic_data + contextual_data + modifier_data
        
        # 数据增强
        print("🔄 进行数据增强...")
        augmented_data = self.augment_samples(all_samples, augment_ratio)
        all_samples.extend(augmented_data)
        
        # 打乱数据
        random.shuffle(all_samples)
        
        # 分割数据集
        train_data, temp_data = train_test_split(
            all_samples, 
            test_size=0.3, 
            random_state=42,
            stratify=[sample["emotion_category"] for sample in all_samples]
        )
        
        val_data, test_data = train_test_split(
            temp_data, 
            test_size=0.5, 
            random_state=42,
            stratify=[sample["emotion_category"] for sample in temp_data]
        )
        
        print(f"✅ 数据准备完成!")
        print(f"📊 训练集: {len(train_data)} 样本")
        print(f"📊 验证集: {len(val_data)} 样本")
        print(f"📊 测试集: {len(test_data)} 样本")
        print(f"📊 总计: {len(all_samples)} 样本")
        
        return train_data, val_data, test_data
    
    def save_datasets(self, train_data: List[Dict], val_data: List[Dict], test_data: List[Dict]):
        """保存数据集"""
        # 保存为JSON格式
        datasets = {
            "train": train_data,
            "validation": val_data,
            "test": test_data,
            "metadata": {
                "total_samples": len(train_data) + len(val_data) + len(test_data),
                "train_samples": len(train_data),
                "val_samples": len(val_data),
                "test_samples": len(test_data),
                "categories": len(EMOTION_CATEGORIES),
                "intensity_levels": len(INTENSITY_LEVELS),
                "created_at": datetime.now().isoformat()
            }
        }
        
        with open(DATA_FILES["training_data"], 'w', encoding='utf-8') as f:
            json.dump(datasets, f, ensure_ascii=False, indent=2)
        
        # 保存为CSV格式（便于查看）
        all_data = []
        for data, split in [(train_data, "train"), (val_data, "val"), (test_data, "test")]:
            for sample in data:
                sample_copy = sample.copy()
                sample_copy["split"] = split
                all_data.append(sample_copy)
        
        df = pd.DataFrame(all_data)
        csv_path = DATA_DIR / "training_data.csv"
        df.to_csv(csv_path, index=False, encoding='utf-8')
        
        print(f"✅ 数据集已保存:")
        print(f"📁 JSON: {DATA_FILES['training_data']}")
        print(f"📁 CSV: {csv_path}")
    
    def analyze_data_distribution(self, data: List[Dict]) -> Dict:
        """分析数据分布"""
        analysis = {
            "total_samples": len(data),
            "category_distribution": {},
            "intensity_distribution": {},
            "source_distribution": {},
            "text_length_stats": {},
            "category_intensity_matrix": {}
        }
        
        # 类别分布
        for sample in data:
            category = sample["emotion_category"]
            analysis["category_distribution"][category] = analysis["category_distribution"].get(category, 0) + 1
        
        # 强度分布
        for sample in data:
            intensity = sample["intensity_level"]
            analysis["intensity_distribution"][intensity] = analysis["intensity_distribution"].get(intensity, 0) + 1
        
        # 来源分布
        for sample in data:
            source = sample["source"]
            analysis["source_distribution"][source] = analysis["source_distribution"].get(source, 0) + 1
        
        # 文本长度统计
        text_lengths = [len(sample["text"]) for sample in data]
        analysis["text_length_stats"] = {
            "min": min(text_lengths),
            "max": max(text_lengths),
            "mean": np.mean(text_lengths),
            "median": np.median(text_lengths),
            "std": np.std(text_lengths)
        }
        
        # 类别-强度矩阵
        for sample in data:
            category = sample["emotion_category"]
            intensity = sample["intensity_level"]
            if category not in analysis["category_intensity_matrix"]:
                analysis["category_intensity_matrix"][category] = {}
            analysis["category_intensity_matrix"][category][intensity] = \
                analysis["category_intensity_matrix"][category].get(intensity, 0) + 1
        
        return analysis
    
    def print_analysis(self, analysis: Dict):
        """打印分析结果"""
        print("📊 数据分析结果:")
        print(f"总样本数: {analysis['total_samples']}")
        
        print("\n📈 类别分布:")
        for category, count in analysis["category_distribution"].items():
            percentage = count / analysis["total_samples"] * 100
            print(f"  {category}: {count} ({percentage:.1f}%)")
        
        print("\n📈 强度分布:")
        for intensity, count in analysis["intensity_distribution"].items():
            percentage = count / analysis["total_samples"] * 100
            print(f"  {intensity}: {count} ({percentage:.1f}%)")
        
        print("\n📈 来源分布:")
        for source, count in analysis["source_distribution"].items():
            percentage = count / analysis["total_samples"] * 100
            print(f"  {source}: {count} ({percentage:.1f}%)")
        
        print("\n📏 文本长度统计:")
        stats = analysis["text_length_stats"]
        print(f"  最小长度: {stats['min']}")
        print(f"  最大长度: {stats['max']}")
        print(f"  平均长度: {stats['mean']:.1f}")
        print(f"  中位数长度: {stats['median']:.1f}")
        print(f"  标准差: {stats['std']:.1f}")

    def load_manual_csv_data(self, csv_path: str = None) -> List[Dict]:
        """
        加载手动采集的CSV训练数据
        
        Args:
            csv_path: CSV文件路径，默认使用配置中的路径
            
        Returns:
            training_samples: 训练样本列表
        """
        if csv_path is None:
            csv_path = DATA_DIR / "training_data.csv"
        
        print(f"开始加载手动采集的CSV数据: {csv_path}")
        
        # 读取CSV文件
        df = pd.read_csv(csv_path, encoding='utf-8')
        
        # 转换为标准格式
        training_samples = []
        for _, row in df.iterrows():
            sample = {
                "text": row["text"],
                "emotion_category": row["emotion_category"],
                "intensity_level": row["intensity_level"],
                "category_id": row.get("category_id", ""),
                "level_id": row.get("level_id", ""),
                "intensity_score": row.get("intensity_score", 0.0),
                "source": row.get("source", "manual"),
                "data_layer": row.get("data_layer", "unknown"),
                "timestamp": datetime.now().isoformat()
            }
            training_samples.append(sample)
        
        print(f"成功加载 {len(training_samples)} 个手动采集的训练样本")
        
        # 数据统计
        category_counts = {}
        intensity_counts = {}
        
        for sample in training_samples:
            category = sample["emotion_category"]
            intensity = sample["intensity_level"]
            
            category_counts[category] = category_counts.get(category, 0) + 1
            intensity_counts[intensity] = intensity_counts.get(intensity, 0) + 1
        
        print("数据分布统计:")
        print(f"情感类别分布: {category_counts}")
        print(f"强度级别分布: {intensity_counts}")
        
        return training_samples

    def prepare_data_from_csv(self, csv_path, train_ratio=0.8):
        """直接从CSV文件准备训练和测试数据"""
        df = pd.read_csv(csv_path)
        
        # 添加数字标签
        df['label'] = df['emotion_category'].map(self.label_mapping['emotion_to_label'])
        
        # 转换为所需格式
        data = []
        for _, row in df.iterrows():
            sample = {
                'text': row['text'],
                'emotion_category': row['emotion_category'],
                'intensity_level': row['intensity_level'],
                'label': row['label'],
                'category_id': row['category_id'],
                'level_id': row['level_id'],
                'intensity_score': row['intensity_score']
            }
            data.append(sample)
        
        # 随机分割数据
        train_data, test_data = self._split_data(data, train_ratio)
        
        return train_data, test_data

    def _split_data(self, data, train_ratio):
        """分割数据为训练集和测试集"""
        random.shuffle(data)
        split_idx = int(len(data) * train_ratio)
        return data[:split_idx], data[split_idx:]

    def save_data(self, train_data, test_data, output_dir):
        """保存处理后的数据"""
        os.makedirs(output_dir, exist_ok=True)
        
        train_path = os.path.join(output_dir, 'train_data.json')
        test_path = os.path.join(output_dir, 'test_data.json')
        
        with open(train_path, 'w', encoding='utf-8') as f:
            json.dump(train_data, f, ensure_ascii=False, indent=2)
        
        with open(test_path, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)

    def _load_label_mapping(self):
        """加载标签映射"""
        # 直接使用配置中的情感类别创建映射
        emotion_to_label = {}
        label_to_emotion = {}
        
        for idx, category in enumerate(self.config.EMOTION_CATEGORIES):
            emotion_to_label[category] = idx
            label_to_emotion[idx] = category
        
        return {
            'emotion_to_label': emotion_to_label,
            'label_to_emotion': label_to_emotion
        }

def main():
    """主函数"""
    print("🚀 开始数据准备...")
    
    # 初始化数据准备器
    data_prep = DataPreparation()
    
    # 生成训练数据
    train_data, val_data, test_data = data_prep.prepare_training_data(
        basic_samples=100,
        contextual_samples=50,
        modifier_samples=30,
        augment_ratio=0.2
    )
    
    # 保存数据集
    data_prep.save_datasets(train_data, val_data, test_data)
    
    # 分析数据分布
    print("\n📊 训练集分析:")
    train_analysis = data_prep.analyze_data_distribution(train_data)
    data_prep.print_analysis(train_analysis)
    
    print("\n✅ 数据准备完成!")

if __name__ == "__main__":
    main() 