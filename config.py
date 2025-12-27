"""
铁矿石数据搜索项目配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# API配置
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "MyOpenRouterAPI")

# LLM模型配置
LLM_MODEL_NAME_1 = "anthropic/claude-sonnet-4.5"  # 使用Claude进行数据搜索
LLM_MODEL_NAME_2 = "google/gemini-3-pro-preview"  # 使用Gemini进行数据搜索
LLM_MODEL_NAME_3 = "openai/gpt-5.2"  # 使用GPT-5.2进行数据搜索
LLM_MODEL_NAME = LLM_MODEL_NAME_2
LLM_TEMPERATURE = 0.3  # 较低的温度以获得更准确的数据
LLM_MAX_TOKENS = 50000

# 数据搜索配置
SEARCH_CONFIG = {
    "default_year": 2023,  # 默认搜索年份
    "fallback_years": [2022, 2021, 2020],  # 备选年份
    "min_confidence": 0.6,  # 最低置信度阈值
    "enable_estimation": True,  # 启用估算功能
    "retry_attempts": 3,  # 重试次数
    "timeout": 300  # API超时时间（秒）
}

# 数据项配置
DATA_ITEMS = {
    "domestic_grade": {
        "name": "自产铁矿石品位",
        "unit": "%",
        "description": "该国自产铁矿石的平均含铁量",
        "typical_range": [30, 70]  # 典型范围用于验证
    },
    "domestic_price": {
        "name": "自产铁矿石价格",
        "unit": "USD/吨",
        "description": "该国自产铁矿石的平均价格（美元计价）",
        "typical_range": [20, 200]
    },
    "import_price_australia": {
        "name": "从澳大利亚进口铁矿石价格",
        "unit": "USD/吨",
        "description": "从澳大利亚进口的铁矿石到岸价格（CIF）",
        "typical_range": [50, 250]
    },
    "import_price_brazil": {
        "name": "从巴西进口铁矿石价格",
        "unit": "USD/吨",
        "description": "从巴西进口的铁矿石到岸价格（CIF）",
        "typical_range": [50, 250]
    },
    "import_price_other": {
        "name": "从第三国进口铁矿石价格",
        "unit": "USD/吨",
        "description": "从澳大利亚和巴西以外的主要进口国的铁矿石到岸价格（CIF）",
        "typical_range": [50, 250],
        "requires_source_country": True  # 需要标注来源国家
    },
    "import_grade_other": {
        "name": "从第三国进口铁矿石品位",
        "unit": "%",
        "description": "从第三国进口的铁矿石平均含铁量",
        "typical_range": [30, 70],
        "requires_source_country": True  # 需要标注来源国家
    }
}

# 国家列表配置（按产钢量排序，包含主要产钢国家）
DEFAULT_COUNTRIES = [
    # 前10大产钢国
    "中国", "印度", "日本", "美国", "俄罗斯",
    "韩国", "德国", "土耳其", "巴西", "伊朗",
    "意大利", "越南", "墨西哥", "印度尼西亚", "乌克兰",
    "加拿大", "法国", "西班牙", "波兰", "英国",
    "泰国", "埃及", "澳大利亚", "南非", "阿根廷",
]

# 输出配置
OUTPUT_CONFIG = {
    "directory": "output",
    "excel_filename": "iron_ore_data_{timestamp}.xlsx",
    "json_filename": "iron_ore_data_{timestamp}.json",
    "include_metadata": True,  # 包含搜索元数据
    "include_sources": True,  # 包含数据来源
    "include_confidence": True,  # 包含置信度评分
    "include_source_links": True  # 包含信源链接
}

# 调试配置
DEBUG_MODE = True
VERBOSE_OUTPUT = True

# 估算规则配置
ESTIMATION_RULES = {
    "australia_import": {
        "description": "澳大利亚进口价格估算规则",
        "method": "基于全球基准价格（普氏62%铁矿石指数）",
        "adjustment_factors": {
            "freight_cost": "根据国家到澳大利亚的距离调整运费",
            "grade_difference": "根据品位差异调整价格"
        }
    },
    "brazil_import": {
        "description": "巴西进口价格估算规则",
        "method": "基于全球基准价格和与澳矿的价差",
        "adjustment_factors": {
            "freight_cost": "根据国家到巴西的距离调整运费",
            "quality_premium": "巴西矿通常质量略好，价格略高"
        }
    },
    "domestic_price": {
        "description": "国内矿价格估算规则",
        "method": "基于进口价格和国内生产成本",
        "adjustment_factors": {
            "production_cost": "国内生产成本通常较高",
            "transportation_saving": "节省国际运输成本"
        }
    }
}

# Web搜索增强（可选）
WEB_SEARCH_CONFIG = {
    "enabled": False,  # 是否启用网络搜索（需要额外的API）
    "search_engine": "google",  # 搜索引擎
    "max_results": 20  # 最大搜索结果数
}

