#!/usr/bin/env python3
"""
数据增强脚本：扩充训练数据
"""

import json
import random
import logging
from pathlib import Path
from typing import List, Dict
import config as cfg

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

# 同义词词典
SYNONYMS = {
    # 情感形容词同义词
    "开心": ["高兴", "愉快", "快乐", "喜悦", "欢喜", "兴奋"],
    "悲伤": ["难过", "伤心", "痛苦", "忧伤", "哀伤", "沮丧"],
    "愤怒": ["生气", "恼火", "愤慨", "气愤", "暴怒", "恼怒"],
    "惊讶": ["震惊", "吃惊", "诧异", "惊奇", "意外", "惊愕"],
    "平静": ["安静", "宁静", "淡定", "冷静", "安宁", "祥和"],
    "困惑": ["迷惑", "疑惑", "不解", "茫然", "纳闷", "费解"],
    "厌恶": ["讨厌", "反感", "恶心", "憎恶", "嫌弃", "排斥"],
    "期待": ["期望", "盼望", "希望", "渴望", "等待", "憧憬"],
    "恐惧": ["害怕", "恐慌", "畏惧", "惊恐", "胆怯", "担心"],
    "羞愧": ["惭愧", "羞耻", "不好意思", "脸红", "害羞", "窘迫"],
    "自豪": ["骄傲", "得意", "自信", "荣耀", "光荣", "威风"],
    "忧虑": ["担忧", "焦虑", "忧心", "不安", "紧张", "操心"],
    "感激": ["感谢", "谢谢", "感恩", "感动", "感谢", "致谢"],
    "孤独": ["寂寞", "孤单", "独自", "落单", "形单影只", "孤苦"],
    "委屈": ["冤枉", "不公", "受屈", "憋屈", "心酸", "难受"],
    "忏悔": ["后悔", "懊悔", "悔恨", "内疚", "自责", "愧疚"]
}

# 强度修饰词
INTENSITY_MODIFIERS = {
    "轻度": ["有点", "稍微", "略微", "一点", "些许", "轻微地"],
    "中度": ["比较", "相当", "挺", "蛮", "很", "较为"],
    "重度": ["非常", "特别", "极其", "十分", "相当", "超级"],
    "极度": ["极度", "极其", "超级", "无比", "异常", "格外"]
}

# 句式模板
SENTENCE_TEMPLATES = [
    "{emotion}，{context}",
    "感到{emotion}，{context}",
    "心情{emotion}，{context}",
    "让人{emotion}，{context}",
    "觉得{emotion}，{context}",
    "显得{emotion}，{context}",
    "变得{emotion}，{context}",
    "看起来{emotion}，{context}",
    "听起来{emotion}，{context}",
    "想起来就{emotion}，{context}"
]

def synonym_replacement(text: str, num_replacements: int = 1) -> str:
    """同义词替换"""
    words = text.split()
    new_words = words.copy()
    
    for _ in range(num_replacements):
        for i, word in enumerate(words):
            if word in SYNONYMS:
                synonyms = SYNONYMS[word]
                if synonyms:
                    new_words[i] = random.choice(synonyms)
                    break
    
    return ''.join(new_words) if len(words) == 1 else ' '.join(new_words)

def add_intensity_modifier(text: str, intensity_level: str) -> str:
    """添加强度修饰词"""
    if intensity_level in INTENSITY_MODIFIERS:
        modifier = random.choice(INTENSITY_MODIFIERS[intensity_level])
        # 简单的修饰词添加
        if "，" in text:
            parts = text.split("，", 1)
            return f"{modifier}{parts[0]}，{parts[1]}"
        else:
            return f"{modifier}{text}"
    return text

def paraphrase_sentence(text: str, emotion_category: str) -> str:
    """句式改写"""
    # 提取核心情感词
    emotion_word = emotion_category.replace("类", "")
    
    # 尝试提取上下文
    if "，" in text:
        parts = text.split("，")
        context = parts[-1]  # 取最后一部分作为上下文
    else:
        context = text
    
    # 使用模板生成新句子
    template = random.choice(SENTENCE_TEMPLATES)
    try:
        new_text = template.format(emotion=emotion_word, context=context)
        return new_text
    except:
        return text

def generate_contextual_variations(sample: Dict) -> List[Dict]:
    """生成上下文变体"""
    base_text = sample['text']
    emotion_category = sample['emotion_category']
    intensity_level = sample['intensity_level']
    
    variations = []
    
    # 方法1: 同义词替换
    for _ in range(2):
        new_text = synonym_replacement(base_text, num_replacements=1)
        if new_text != base_text:
            new_sample = sample.copy()
            new_sample['text'] = new_text
            new_sample['source'] = 'augmented_synonym'
            variations.append(new_sample)
    
    # 方法2: 强度修饰词
    modified_text = add_intensity_modifier(base_text, intensity_level)
    if modified_text != base_text:
        new_sample = sample.copy()
        new_sample['text'] = modified_text
        new_sample['source'] = 'augmented_modifier'
        variations.append(new_sample)
    
    # 方法3: 句式改写
    paraphrased_text = paraphrase_sentence(base_text, emotion_category)
    if paraphrased_text != base_text:
        new_sample = sample.copy()
        new_sample['text'] = paraphrased_text
        new_sample['source'] = 'augmented_paraphrase'
        variations.append(new_sample)
    
    return variations

def augment_dataset(data: List[Dict], target_samples_per_class: int = 80) -> List[Dict]:
    """数据增强主函数 - 增加目标样本数"""
    logger.info(f"🚀 开始数据增强，目标：每类{target_samples_per_class}个样本")
    
    # 按类别分组
    class_samples = {}
    for sample in data:
        label = sample['label']
        if label not in class_samples:
            class_samples[label] = []
        class_samples[label].append(sample)
    
    augmented_data = []
    
    for label, samples in class_samples.items():
        emotion_name = cfg.EMOTION_CATEGORIES[label] if label < len(cfg.EMOTION_CATEGORIES) else f"类别{label}"
        current_count = len(samples)
        needed = max(0, target_samples_per_class - current_count)
        
        logger.info(f"📊 {emotion_name}: 当前{current_count}个，需要增加{needed}个")
        
        # 添加原始样本
        augmented_data.extend(samples)
        
        # 生成增强样本 - 多轮增强提高质量
        generated = 0
        max_iterations = 5  # 最多5轮增强
        iteration = 0
        
        while generated < needed and samples and iteration < max_iterations:
            iteration += 1
            for original_sample in samples:
                if generated >= needed:
                    break
                
                # 生成更多变体，提高多样性
                variations = generate_contextual_variations(original_sample)
                
                # 随机选择变体以增加多样性
                random.shuffle(variations)
                for variation in variations:
                    if generated >= needed:
                        break
                    # 添加迭代标记，避免重复
                    variation['augmentation_round'] = iteration
                    augmented_data.append(variation)
                    generated += 1
    
    # 打乱数据顺序
    random.shuffle(augmented_data)
    
    logger.info(f"✅ 数据增强完成：{len(data)} → {len(augmented_data)} 样本")
    return augmented_data

def main():
    """主函数"""
    logger.info("🚀 开始数据增强...")
    
    # 加载原始训练数据
    train_file = Path('data/train_data.json')
    if not train_file.exists():
        logger.error("❌ 找不到训练数据文件: data/train_data.json")
        return
    
    with open(train_file, 'r', encoding='utf-8') as f:
        original_data = json.load(f)
    
    logger.info(f"📊 原始训练数据: {len(original_data)} 样本")
    
    # 数据增强
    augmented_data = augment_dataset(original_data, target_samples_per_class=80)
    
    # 保存增强后的数据
    augmented_file = Path('data/train_data_augmented.json')
    with open(augmented_file, 'w', encoding='utf-8') as f:
        json.dump(augmented_data, f, ensure_ascii=False, indent=2)
    
    logger.info(f"💾 增强数据已保存到: {augmented_file}")
    
    # 统计结果
    from collections import Counter
    label_counts = Counter([item['label'] for item in augmented_data])
    
    logger.info("\n📈 增强后的数据分布:")
    for label in sorted(label_counts.keys()):
        emotion_name = cfg.EMOTION_CATEGORIES[label] if label < len(cfg.EMOTION_CATEGORIES) else f"类别{label}"
        count = label_counts[label]
        logger.info(f"   {label}: {emotion_name} - {count} 样本")
    
    logger.info(f"\n🎉 数据增强完成！")
    logger.info(f"   原始样本: {len(original_data)}")
    logger.info(f"   增强样本: {len(augmented_data)}")
    logger.info(f"   增长倍数: {len(augmented_data) / len(original_data):.1f}x")
    
    logger.info("\n💡 下一步：使用增强数据重新训练")
    logger.info("   python train_with_augmented_data.py")

if __name__ == "__main__":
    main() 