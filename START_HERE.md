# 🎯 从这里开始

欢迎使用 **铁矿石数据搜索工具**！

## 📋 项目简介

这是一个利用大语言模型(LLM)智能搜索各国铁矿石数据的工具。

**搜索的数据包括：**
- ✅ 自产铁矿石品位（含铁量%）
- ✅ 自产铁矿石价格（美元/吨）
- ✅ 从澳大利亚进口的铁矿石价格（到岸价）
- ✅ 从巴西进口的铁矿石价格（到岸价）

## 🚀 三步快速开始

### 第1步：安装依赖

```bash
pip install -r requirements.txt
```

### 第2步：配置API密钥

创建 `.env` 文件，添加：

```
OPENROUTER_API_KEY=你的API密钥
```

> 💡 在 https://openrouter.ai/ 获取API密钥

### 第3步：运行程序

```bash
python main.py --default
```

就这么简单！结果会保存在 `output/` 目录。

## 📚 文档导航

根据你的需求选择：

### 🏃 我想快速上手
→ **[QUICKSTART.md](QUICKSTART.md)** - 5分钟快速指南

### 📖 我想了解详细功能
→ **[README.md](README.md)** - 完整使用文档

### 🏗️ 我想了解技术架构
→ **[PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)** - 技术设计文档

### 🇨🇳 我想看中文说明
→ **[项目说明.md](项目说明.md)** - 中文项目说明

### 📝 我想看代码示例
→ **[example_usage.py](example_usage.py)** - 5个使用示例

### ✅ 我想验证项目
→ 运行 `python test_structure.py` - 项目结构测试

## 💡 使用示例

### 示例1：使用默认配置

```bash
python main.py --default
```

搜索10个默认国家（中国、日本、韩国等）的数据。

### 示例2：搜索特定国家

```bash
python main.py -c 中国 美国 德国
```

### 示例3：指定年份

```bash
python main.py -c 澳大利亚 -y 2022
```

### 示例4：交互式模式

```bash
python main.py -i
```

程序会引导你输入国家和年份。

## 📂 项目结构

```
proj1/
│
├── 📄 核心代码
│   ├── config.py           # 配置文件
│   ├── llm_client.py       # LLM客户端
│   ├── data_searcher.py    # 数据搜索核心
│   └── main.py            # 主程序入口
│
├── 📚 文档
│   ├── START_HERE.md       # 本文件（从这里开始）
│   ├── QUICKSTART.md       # 快速开始
│   ├── README.md          # 完整文档
│   ├── PROJECT_OVERVIEW.md # 技术文档
│   ├── 项目说明.md         # 中文说明
│   └── 项目完成总结.txt    # 项目总结
│
├── 💻 示例和测试
│   ├── example_usage.py    # 使用示例
│   └── test_structure.py   # 项目测试
│
├── ⚙️ 配置文件
│   ├── requirements.txt    # Python依赖
│   ├── env_template.txt    # 环境变量模板
│   └── .gitignore         # Git忽略规则
│
└── 📁 output/             # 输出目录
```

## ✨ 核心功能

### 🔍 智能搜索
利用LLM的知识库自动查找数据，无需手动搜索。

### 📊 数据验证
自动验证数据合理性，提供置信度评分。

### 🎯 智能估算
对缺失数据进行合理估算，并明确标注。

### 📤 多格式导出
支持导出为Excel和JSON格式，包含完整元数据。

### 🌍 批量处理
一次性处理多个国家的数据。

## 🎓 学习路径

### 新手路径
1. 阅读本文件 ✓
2. 查看 [QUICKSTART.md](QUICKSTART.md)
3. 运行 `python main.py --default`
4. 查看 output/ 目录的结果

### 进阶路径
1. 阅读 [README.md](README.md)
2. 运行 [example_usage.py](example_usage.py)
3. 修改 [config.py](config.py) 自定义配置
4. 查看 [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)

### 开发者路径
1. 阅读 [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
2. 查看源代码注释
3. 运行 `python test_structure.py`
4. 修改和扩展功能

## ⚙️ 配置选项

### 更换LLM模型

在 `config.py` 中修改：

```python
LLM_MODEL_NAME = "anthropic/claude-3.7-sonnet"  # 高质量
# 或
LLM_MODEL_NAME = "google/gemini-2.5-flash"      # 快速便宜
# 或
LLM_MODEL_NAME = "deepseek/deepseek-r1-0528:free"  # 免费
```

### 自定义国家列表

在 `config.py` 中修改：

```python
DEFAULT_COUNTRIES = [
    "你想搜索的国家1",
    "你想搜索的国家2",
    # 添加更多...
]
```

### 调整搜索参数

在 `config.py` 中修改：

```python
SEARCH_CONFIG = {
    "default_year": 2023,        # 默认年份
    "enable_estimation": True,    # 启用估算
    "min_confidence": 0.6,       # 最低置信度
}
```

## 🔧 常见问题

### Q: API密钥在哪里获取？
A: 访问 https://openrouter.ai/ 注册并生成密钥。

### Q: 如何验证项目是否正确安装？
A: 运行 `python test_structure.py`，应该看到"所有测试通过"。

### Q: 数据准确吗？
A: LLM提供的数据有一定参考价值，但建议对关键数据进行人工验证。查看置信度评分。

### Q: 如何只搜索一个国家？
A: 运行 `python main.py -c 中国`

### Q: 结果保存在哪里？
A: 保存在 `output/` 目录，文件名包含时间戳。

### Q: 如何导出为Excel？
A: 默认就会导出Excel文件（需要安装pandas和openpyxl）。

## 📞 获取帮助

### 查看帮助信息
```bash
python main.py --help
```

### 运行测试
```bash
python test_structure.py
```

### 查看示例
```bash
python example_usage.py
```

## ⚠️ 重要提示

1. **API费用**: OpenRouter API可能产生费用，请注意控制使用量
2. **数据验证**: 建议对重要数据进行人工验证
3. **置信度**: 关注置信度评分，低置信度数据需要额外验证
4. **估算标注**: 所有估算数据都会明确标注

## 🎉 开始使用

现在你已经了解了基本信息，可以开始使用了！

**推荐的第一步：**

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置API密钥（编辑 .env 文件）

# 3. 测试项目
python test_structure.py

# 4. 运行程序
python main.py --default

# 5. 查看结果
# 在 output/ 目录下
```

## 📖 更多资源

- **快速指南**: [QUICKSTART.md](QUICKSTART.md)
- **完整文档**: [README.md](README.md)
- **技术文档**: [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
- **中文说明**: [项目说明.md](项目说明.md)
- **代码示例**: [example_usage.py](example_usage.py)

---

**祝使用愉快！** 🚀

如有问题，请查看文档或联系项目维护者。

