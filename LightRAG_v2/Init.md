## 安装步骤

### 环境要求

- Python 3.8+ 

### 1. 克隆项目

```bash
git clone https://github.com/your-username/LightRAG.git
cd LightRAG
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动后端服务

```bash
python rag_api.py
```

同时保证ollama在后台运行
```bash
ollama serve
```

启动成功后，后端接口会服务将运行在 http://localhost:11111

## 使用方法

### 1. 测试界面

打开 `test_api.html` 文件，编辑器上方点击运行菜单中的 "Run"/"调试运行" 按钮，即可在浏览器中打开测试界面。

### 2. 上传文档

在测试界面中，点击 "Upload Book" 部分的 "选择文件" 按钮，选择要分析的文档（支持 .txt, .pdf, .docx 等格式），然后点击 "Upload" 按钮。

### 3. 查询

在 "Query" 部分输入查询文本，选择查询模式（全局/局部），然后点击 "Submit Query" 按钮获取回答。

- **全局模式**：在整个文档范围内检索相关信息
- **局部模式**：在上下文相关的文档片段中检索信息

### 4. 知识图谱管理

#### 生成知识图谱

上传文档后，点击 "Knowledge Graph" 部分的 "Generate Graph" 按钮自动生成知识图谱并可视化显示。

#### 自定义知识图谱

在 "Knowledge Graph Management" 部分：

- **插入自定义知识图谱**：在文本框中输入符合格式的 JSON 数据，点击 "Insert Knowledge Graph" 按钮
- **删除实体**：输入实体名称，点击 "Delete Entity" 按钮
- **删除文档**：输入文档 ID，点击 "Delete Document" 按钮

### 5. 知识图谱测试专区

在 "知识图谱测试专区" 部分：

- 点击 "加载测试数据" 按钮加载示例知识图谱数据
- 点击 "测试插入" 按钮测试插入功能
- 点击 "清空数据" 按钮清空测试数据


