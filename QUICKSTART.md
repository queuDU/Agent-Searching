# 快速开始指南

## 5分钟上手

### 第1步: 安装依赖

```bash
cd proj1
pip install -r requirements.txt
```

### 第2步: 配置API密钥

**方法1: 使用环境变量（推荐）**

在项目根目录创建 `.env` 文件：

```
OPENROUTER_API_KEY=你的密钥
```

**方法2: 直接修改配置文件**

编辑 `config.py`，找到：

```python
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "MyOpenRouterAPI")
```

改为：

```python
OPENROUTER_API_KEY = "你的密钥"
```

### 第3步: 运行程序

**最简单的方式 - 使用默认配置：**

```bash
python main.py --default
```

这将搜索配置文件中默认的10个国家（中国、日本、韩国等）的数据。

**交互式方式：**

```bash
python main.py -i
```

根据提示输入国家和年份。

**指定国家：**

```bash
python main.py -c 中国 美国 德国
```

### 第4步: 查看结果

结果会保存在 `output/` 目录下：

- `iron_ore_data_YYYYMMDD_HHMMSS.xlsx` - Excel格式
- `iron_ore_data_YYYYMMDD_HHMMSS.json` - JSON格式

## 常用命令

```bash
# 搜索默认国家列表（2023年数据）
python main.py --default

# 搜索特定国家
python main.py -c 中国 印度 巴西

# 指定年份
python main.py -c 澳大利亚 -y 2022

# 只导出JSON，不导出Excel
python main.py --default --no-excel

# 交互式模式（最友好）
python main.py -i
```

## 配置自定义国家列表

编辑 `config.py`，修改：

```python
DEFAULT_COUNTRIES = [
    "你想搜索的国家1",
    "你想搜索的国家2",
    # 添加更多...
]
```

然后运行：

```bash
python main.py --default
```

## 示例代码

如果想在自己的代码中使用：

```python
from llm_client import get_llm_client
from data_searcher import IronOreDataSearcher, DataExporter

# 初始化
llm_client = get_llm_client()
searcher = IronOreDataSearcher(llm_client)

# 搜索单个国家
result = searcher.search_country_data("中国", year=2023)

# 搜索多个国家
results = searcher.search_multiple_countries(["中国", "日本"], year=2023)

# 导出
DataExporter.export_to_excel(results, "output/my_results.xlsx")
```

更多示例见 `example_usage.py`。

## 故障排除

### API密钥错误

```
错误: API请求失败: 401
```

**解决**: 检查API密钥是否正确配置。

### 网络超时

```
错误: API请求失败: timeout
```

**解决**: 
1. 检查网络连接
2. 在 `config.py` 中增加超时时间：
   ```python
   SEARCH_CONFIG = {
       "timeout": 600  # 增加到10分钟
   }
   ```

### 缺少依赖

```
ModuleNotFoundError: No module named 'pandas'
```

**解决**: 

```bash
pip install -r requirements.txt
```

## 获取API密钥

1. 访问 https://openrouter.ai/
2. 注册账号
3. 在账号设置中生成API密钥
4. 复制密钥到配置文件

## 下一步

- 阅读完整文档: `README.md`
- 查看使用示例: `example_usage.py`
- 自定义配置: `config.py`
- 修改搜索逻辑: `data_searcher.py`

## 需要帮助？

- 查看完整文档: README.md
- 检查配置文件: config.py
- 运行示例脚本: python example_usage.py

