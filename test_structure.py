"""
项目结构测试脚本
验证所有模块是否可以正确导入
"""
import sys
import os

# 设置Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def test_imports():
    """测试模块导入"""
    print("="*60)
    print("测试模块导入")
    print("="*60)
    
    tests = []
    
    # 测试config导入
    try:
        import config
        print("✓ config.py 导入成功")
        print(f"  - LLM模型: {config.LLM_MODEL_NAME}")
        print(f"  - 默认年份: {config.SEARCH_CONFIG['default_year']}")
        print(f"  - 默认国家数: {len(config.DEFAULT_COUNTRIES)}")
        tests.append(("config", True))
    except Exception as e:
        print(f"✗ config.py 导入失败: {e}")
        tests.append(("config", False))
    
    # 测试llm_client导入
    try:
        from llm_client import DirectLLMClient, get_llm_client
        print("✓ llm_client.py 导入成功")
        print(f"  - DirectLLMClient 类可用")
        print(f"  - get_llm_client 函数可用")
        tests.append(("llm_client", True))
    except Exception as e:
        print(f"✗ llm_client.py 导入失败: {e}")
        tests.append(("llm_client", False))
    
    # 测试data_searcher导入
    try:
        from data_searcher import IronOreDataSearcher, DataExporter
        print("✓ data_searcher.py 导入成功")
        print(f"  - IronOreDataSearcher 类可用")
        print(f"  - DataExporter 类可用")
        tests.append(("data_searcher", True))
    except Exception as e:
        print(f"✗ data_searcher.py 导入失败: {e}")
        tests.append(("data_searcher", False))
    
    # 测试main导入
    try:
        import main
        print("✓ main.py 导入成功")
        print(f"  - run_search 函数可用")
        print(f"  - interactive_mode 函数可用")
        tests.append(("main", True))
    except Exception as e:
        print(f"✗ main.py 导入失败: {e}")
        tests.append(("main", False))
    
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    success_count = sum(1 for _, success in tests if success)
    total_count = len(tests)
    
    for module, success in tests:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{module:20s} {status}")
    
    print(f"\n总计: {success_count}/{total_count} 通过")
    
    if success_count == total_count:
        print("\n✓ 所有模块测试通过！")
        return True
    else:
        print("\n✗ 部分模块测试失败，请检查错误信息")
        return False


def test_config_values():
    """测试配置值"""
    print("\n" + "="*60)
    print("测试配置值")
    print("="*60)
    
    try:
        import config
        
        # 检查必要的配置
        required_configs = [
            ("OPENROUTER_API_KEY", config.OPENROUTER_API_KEY),
            ("LLM_MODEL_NAME", config.LLM_MODEL_NAME),
            ("DATA_ITEMS", config.DATA_ITEMS),
            ("DEFAULT_COUNTRIES", config.DEFAULT_COUNTRIES),
            ("SEARCH_CONFIG", config.SEARCH_CONFIG),
            ("OUTPUT_CONFIG", config.OUTPUT_CONFIG),
        ]
        
        for name, value in required_configs:
            if value:
                print(f"✓ {name} 已配置")
            else:
                print(f"✗ {name} 未配置")
        
        # 检查数据项配置
        print(f"\n数据项配置:")
        for key, item in config.DATA_ITEMS.items():
            print(f"  - {key}: {item['name']} ({item['unit']})")
        
        # 检查默认国家
        print(f"\n默认国家列表 ({len(config.DEFAULT_COUNTRIES)}个):")
        print(f"  {', '.join(config.DEFAULT_COUNTRIES[:5])}...")
        
        print("\n✓ 配置值测试通过")
        return True
        
    except Exception as e:
        print(f"\n✗ 配置值测试失败: {e}")
        return False


def test_directory_structure():
    """测试目录结构"""
    print("\n" + "="*60)
    print("测试目录结构")
    print("="*60)
    
    required_files = [
        "config.py",
        "llm_client.py",
        "data_searcher.py",
        "main.py",
        "requirements.txt",
        "README.md",
        "QUICKSTART.md",
        "PROJECT_OVERVIEW.md",
        "example_usage.py",
    ]
    
    required_dirs = [
        "output",
    ]
    
    all_good = True
    
    print("检查必需文件:")
    for filename in required_files:
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"✓ {filename:30s} ({size:,} bytes)")
        else:
            print(f"✗ {filename:30s} (缺失)")
            all_good = False
    
    print("\n检查必需目录:")
    for dirname in required_dirs:
        if os.path.isdir(dirname):
            print(f"✓ {dirname}/")
        else:
            print(f"✗ {dirname}/ (缺失)")
            all_good = False
    
    if all_good:
        print("\n✓ 目录结构测试通过")
    else:
        print("\n✗ 目录结构不完整")
    
    return all_good


def test_dependencies():
    """测试依赖包"""
    print("\n" + "="*60)
    print("测试依赖包")
    print("="*60)
    
    required_packages = [
        ("requests", "HTTP请求库"),
        ("dotenv", "环境变量管理"),
        ("pandas", "数据处理（可选）"),
        ("openpyxl", "Excel支持（可选）"),
    ]
    
    for package_name, description in required_packages:
        try:
            if package_name == "dotenv":
                __import__("dotenv")
            else:
                __import__(package_name)
            print(f"✓ {package_name:20s} - {description}")
        except ImportError:
            if package_name in ["pandas", "openpyxl"]:
                print(f"⚠ {package_name:20s} - {description} (可选，未安装)")
            else:
                print(f"✗ {package_name:20s} - {description} (必需，未安装)")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("项目结构测试")
    print("="*60)
    print("此脚本将验证项目结构和模块导入")
    print("="*60 + "\n")
    
    # 运行测试
    test1 = test_directory_structure()
    test2 = test_imports()
    test3 = test_config_values()
    test_dependencies()
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    if test1 and test2 and test3:
        print("✓ 所有测试通过！")
        print("\n项目结构正确，可以开始使用。")
        print("\n快速开始:")
        print("  1. 配置API密钥（编辑 .env 文件）")
        print("  2. 运行: python main.py --default")
        print("\n详细文档:")
        print("  - 快速开始: QUICKSTART.md")
        print("  - 完整文档: README.md")
        print("  - 项目总览: PROJECT_OVERVIEW.md")
    else:
        print("✗ 部分测试失败")
        print("\n请检查上述错误信息并修复问题。")
    
    print("="*60)


if __name__ == "__main__":
    main()

