# VRM情感分类模型

##  快速开始

### 环境安装

```bash
# 克隆项目
git clone <repository-url>
cd VrmEmotionSystem

# 安装依赖
pip install -r requirements.txt
```


#### 1. 下载预训练模型
```bash
python download_model.py
```

#### 2. 使用增强数据训练模型
```bash
python train_with_augmented_data.py
```

#### 3. 交互式测试
```bash
python test_emotion.py
```

##  系统架构

```
中文文本输入 → 情感分类器 → 情感类别 → 强度匹配 → 预制VRM参数 → 输出
```

## 核心组件

1. **情感分类器** (`emotion_classifier.py`)
   - 基于chinese-roberta-wwm-ext微调
   - 16类情感分类：开心、悲伤、愤怒、惊讶、平静、困惑、厌恶、期待、恐惧、羞愧、自豪、忧虑、感激、孤独、委屈、忏悔

2. **数据准备与增强** (`data_preparation.py` 和 `data_augmentation.py`)
   - 处理手动数据和生成增强样本

3. **训练管道** (`training_pipeline.py` 和 `train_with_augmented_data.py`)
   - 端到端的训练流程，使用增强数据进行模型训练

4. **测试脚本** (`test_emotion.py`)
   - 交互式测试模型预测

5. **API封装** (`emotion_api.py`)
   - 提供情感分析接口


##  项目结构

```
VrmEmotionSystem/
├── README.md                      # 项目说明
├── requirements.txt               # 依赖包
├── config.py                     # 配置文件
├── 
├── # 核心组件
├── emotion_classifier.py         # 情感分类器 (16类)
├── emotion_api.py                # 情感分析API
├── test_emotion.py               # 测试脚本
├── data_augmentation.py          # 数据增强
├── download_model.py             # 模型下载
├── train_with_augmented_data.py  # 增强数据训练
├── training_pipeline.py          # 训练管道
├── data_preparation.py           # 数据准备
├── 
├── # 数据和配置
├── emotion_categories.json       # 情感类别定义 (16类×4强度=64组合)
├── vrm_parameters.json           # VRM参数映射表 (64种VRM参数组合)
├── word_library.json             # 词语库 (约1600个情感词汇)
├── 
├── # 运行时目录
├── pre_model/                    # 预训练模型
├── data/                         # 数据文件
└── models/                       # 训练模型文件
```