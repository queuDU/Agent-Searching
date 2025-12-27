"""
使用示例脚本
演示如何在代码中使用铁矿石数据搜索工具
"""
from llm_client import get_llm_client
from data_searcher import IronOreDataSearcher, DataExporter
from config import DEFAULT_COUNTRIES


def example_1_basic_search():
    """示例1: 基本搜索"""
    print("="*60)
    print("示例1: 基本搜索单个国家")
    print("="*60)
    
    # 初始化
    llm_client = get_llm_client()
    searcher = IronOreDataSearcher(llm_client)
    
    # 搜索中国的数据
    result = searcher.search_country_data("中国", year=2023)
    
    # 打印结果
    print(f"\n国家: {result['country']}")
    print(f"年份: {result['year']}")
    print(f"状态: {result['metadata']['search_status']}")
    print("\n数据:")
    for key, value in result['data'].items():
        print(f"  {key}: {value}")


def example_2_multiple_countries():
    """示例2: 批量搜索多个国家"""
    print("\n" + "="*60)
    print("示例2: 批量搜索多个国家")
    print("="*60)
    
    # 初始化
    llm_client = get_llm_client()
    searcher = IronOreDataSearcher(llm_client)
    
    # 搜索多个国家
    countries = ["中国", "日本", "韩国"]
    results = searcher.search_multiple_countries(countries, year=2023)
    
    # 导出为Excel
    DataExporter.export_to_excel(results, "output/example_multiple.xlsx")
    print(f"\n结果已导出到: output/example_multiple.xlsx")


def example_3_custom_countries():
    """示例3: 自定义国家列表"""
    print("\n" + "="*60)
    print("示例3: 自定义国家列表")
    print("="*60)
    
    # 初始化
    llm_client = get_llm_client()
    searcher = IronOreDataSearcher(llm_client)
    
    # 自定义国家列表 - 主要铁矿石生产国
    major_producers = ["澳大利亚", "巴西", "中国", "印度", "俄罗斯"]
    
    results = searcher.search_multiple_countries(major_producers, year=2023)
    
    # 同时导出为Excel和JSON
    DataExporter.export_to_excel(results, "output/major_producers.xlsx")
    DataExporter.export_to_json(results, "output/major_producers.json")
    
    print(f"\n结果已导出")


def example_4_analyze_results():
    """示例4: 分析搜索结果"""
    print("\n" + "="*60)
    print("示例4: 分析搜索结果")
    print("="*60)
    
    # 初始化并搜索
    llm_client = get_llm_client()
    searcher = IronOreDataSearcher(llm_client)
    
    countries = ["中国", "印度"]
    results = searcher.search_multiple_countries(countries, year=2023)
    
    # 分析结果
    print("\n分析结果:")
    for result in results:
        country = result['country']
        data = result['data']
        metadata = result['metadata']
        
        print(f"\n{country}:")
        
        # 检查数据完整性
        missing_count = sum(1 for v in data.values() if v is None)
        estimated_count = sum(1 for v in metadata['estimation_flags'].values() if v)
        
        print(f"  数据完整性: {len(data) - missing_count}/{len(data)}")
        print(f"  估算数据: {estimated_count}")
        
        # 计算平均置信度
        confidence_scores = list(metadata['confidence_scores'].values())
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            print(f"  平均置信度: {avg_confidence:.2f}")
        
        # 显示备注
        if metadata['notes']:
            print(f"  备注: {metadata['notes'][0]}")


def example_5_export_formats():
    """示例5: 不同的导出格式"""
    print("\n" + "="*60)
    print("示例5: 不同的导出格式")
    print("="*60)
    
    # 初始化并搜索
    llm_client = get_llm_client()
    searcher = IronOreDataSearcher(llm_client)
    
    result = searcher.search_country_data("德国", year=2023)
    results = [result]
    
    # 导出为字典
    dict_data = DataExporter.export_to_dict(results)
    print(f"\n导出为字典:")
    print(f"  包含国家: {list(dict_data['countries'].keys())}")
    print(f"  数据项: {dict_data['metadata']['data_items']}")
    
    # 导出为JSON
    DataExporter.export_to_json(results, "output/germany_data.json")
    print(f"\n已导出JSON文件")
    
    # 导出为Excel
    DataExporter.export_to_excel(results, "output/germany_data.xlsx")
    print(f"已导出Excel文件")


def main():
    """运行所有示例"""
    print("\n" + "="*60)
    print("铁矿石数据搜索工具 - 使用示例")
    print("="*60)
    
    try:
        # 选择要运行的示例
        print("\n请选择要运行的示例:")
        print("1. 基本搜索单个国家")
        print("2. 批量搜索多个国家")
        print("3. 自定义国家列表")
        print("4. 分析搜索结果")
        print("5. 不同的导出格式")
        print("6. 运行所有示例")
        
        choice = input("\n请输入选项 (1-6): ").strip()
        
        if choice == "1":
            example_1_basic_search()
        elif choice == "2":
            example_2_multiple_countries()
        elif choice == "3":
            example_3_custom_countries()
        elif choice == "4":
            example_4_analyze_results()
        elif choice == "5":
            example_5_export_formats()
        elif choice == "6":
            example_1_basic_search()
            example_2_multiple_countries()
            example_3_custom_countries()
            example_4_analyze_results()
            example_5_export_formats()
        else:
            print("无效选项")
            return
        
        print("\n" + "="*60)
        print("示例运行完成!")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

