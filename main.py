"""
铁矿石数据搜索工具 - 主程序入口
利用LLM API智能搜索和整理各国铁矿石数据
"""
import os
import sys
import argparse
from datetime import datetime
from typing import List

from llm_client import get_llm_client
from data_searcher import IronOreDataSearcher, DataExporter
from config import (
    DEFAULT_COUNTRIES,
    SEARCH_CONFIG,
    OUTPUT_CONFIG,
    DEBUG_MODE,
    LLM_MODEL_NAME
)


def get_output_filepath(format_type: str = "excel") -> str:
    """
    生成输出文件路径
    
    Args:
        format_type: 文件格式 ("excel" 或 "json")
    
    Returns:
        完整的文件路径
    """
    # 确保输出目录存在
    output_dir = OUTPUT_CONFIG["directory"]
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 生成带时间戳的文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if format_type == "excel":
        filename = OUTPUT_CONFIG["excel_filename"].format(timestamp=timestamp)
    elif format_type == "json":
        filename = OUTPUT_CONFIG["json_filename"].format(timestamp=timestamp)
    else:
        raise ValueError(f"不支持的格式: {format_type}")
    
    return os.path.join(output_dir, filename)


def run_search(
    countries: List[str] = None,
    year: int = None,
    output_excel: bool = True,
    output_json: bool = True,
    model_name: str = None
):
    """
    运行数据搜索
    
    Args:
        countries: 国家列表（默认使用配置中的国家列表）
        year: 年份（默认使用配置中的默认年份）
        output_excel: 是否导出Excel
        output_json: 是否导出JSON
        model_name: LLM模型名称（默认使用配置中的模型）
    """
    print("="*60)
    print("铁矿石数据搜索工具")
    print("="*60)
    print(f"模式: {'调试模式' if DEBUG_MODE else '生产模式'}")
    
    # 使用默认值
    if countries is None:
        countries = DEFAULT_COUNTRIES
    
    if year is None:
        year = SEARCH_CONFIG["default_year"]
    
    if model_name is None:
        model_name = LLM_MODEL_NAME
    
    print(f"目标国家: {', '.join(countries)}")
    print(f"目标年份: {year}")
    print(f"LLM模型: {model_name}")
    print(f"启用估算: {'是' if SEARCH_CONFIG['enable_estimation'] else '否'}")
    print("="*60)
    
    # 初始化LLM客户端（使用指定的模型）
    print("\n初始化LLM客户端...")
    llm_client = get_llm_client(model_name=model_name)
    
    # 初始化数据搜索器
    print("初始化数据搜索器...")
    searcher = IronOreDataSearcher(llm_client)
    
    # 执行搜索
    print("\n开始搜索数据...")
    start_time = datetime.now()
    
    results = searcher.search_multiple_countries(countries, year)
    
    end_time = datetime.now()
    elapsed = (end_time - start_time).total_seconds()
    
    print(f"\n搜索完成! 总耗时: {elapsed:.2f}秒")
    
    # 导出结果
    print("\n导出结果...")
    
    if output_excel:
        excel_path = get_output_filepath("excel")
        DataExporter.export_to_excel(results, excel_path)
    
    if output_json:
        json_path = get_output_filepath("json")
        DataExporter.export_to_json(results, json_path)
    
    # 打印统计信息
    print("\n" + "="*60)
    print("搜索统计")
    print("="*60)
    
    success_count = sum(1 for r in results if r["metadata"]["search_status"] == "success")
    error_count = len(results) - success_count
    
    print(f"总国家数: {len(results)}")
    print(f"成功: {success_count}")
    print(f"失败: {error_count}")
    
    # 统计估算数据
    total_estimations = 0
    for result in results:
        estimation_flags = result["metadata"]["estimation_flags"]
        total_estimations += sum(1 for v in estimation_flags.values() if v)
    
    print(f"估算数据项: {total_estimations}")
    print("="*60)


def interactive_mode():
    """交互式模式"""
    print("\n" + "="*60)
    print("铁矿石数据搜索工具 - 交互式模式")
    print("="*60)
    
    # 输入国家列表
    print("\n请输入要搜索的国家（多个国家用逗号分隔）")
    print(f"直接回车使用默认列表: {', '.join(DEFAULT_COUNTRIES[:3])}...")
    country_input = input("国家列表: ").strip()
    
    if country_input:
        countries = [c.strip() for c in country_input.split(',')]
    else:
        countries = DEFAULT_COUNTRIES
    
    # 输入年份
    print(f"\n请输入年份（直接回车使用默认: {SEARCH_CONFIG['default_year']}）")
    year_input = input("年份: ").strip()
    
    if year_input:
        try:
            year = int(year_input)
        except ValueError:
            print(f"无效年份，使用默认值: {SEARCH_CONFIG['default_year']}")
            year = SEARCH_CONFIG['default_year']
    else:
        year = SEARCH_CONFIG['default_year']
    
    # 输入LLM模型
    print(f"\n请输入LLM模型名称（直接回车使用默认: {LLM_MODEL_NAME}）")
    print("可选模型示例:")
    print("  - anthropic/claude-3.7-sonnet")
    print("  - google/gemini-2.5-flash")
    print("  - openai/gpt-4o")
    model_input = input("模型名称: ").strip()
    
    if model_input:
        model_name = model_input
    else:
        model_name = None  # 使用默认值
    
    # 确认
    print("\n" + "-"*60)
    print("搜索配置:")
    print(f"  国家: {', '.join(countries)}")
    print(f"  年份: {year}")
    print(f"  模型: {model_name if model_name else LLM_MODEL_NAME}")
    print("-"*60)
    
    confirm = input("\n确认开始搜索? (y/n): ").strip().lower()
    
    if confirm == 'y':
        run_search(countries=countries, year=year, model_name=model_name)
    else:
        print("搜索已取消")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="铁矿石数据搜索工具 - 利用LLM智能搜索各国铁矿石数据"
    )
    
    parser.add_argument(
        "-c", "--countries",
        nargs="+",
        help="指定国家列表（空格分隔）"
    )
    
    parser.add_argument(
        "-y", "--year",
        type=int,
        help=f"指定年份（默认: {SEARCH_CONFIG['default_year']}）"
    )
    
    parser.add_argument(
        "-m", "--model",
        type=str,
        help=f"指定LLM模型名称（默认: {LLM_MODEL_NAME}）"
    )
    
    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="交互式模式"
    )
    
    parser.add_argument(
        "--no-excel",
        action="store_true",
        help="不导出Excel文件"
    )
    
    parser.add_argument(
        "--no-json",
        action="store_true",
        help="不导出JSON文件"
    )
    
    parser.add_argument(
        "--default",
        action="store_true",
        help="使用默认配置运行"
    )
    
    args = parser.parse_args()
    
    try:
        if args.interactive:
            # 交互式模式
            interactive_mode()
        elif args.default:
            # 默认配置模式
            print("\n使用默认配置运行...")
            run_search(
                model_name=args.model,
                output_excel=not args.no_excel,
                output_json=not args.no_json
            )
        elif args.countries:
            # 命令行参数模式
            run_search(
                countries=args.countries,
                year=args.year,
                model_name=args.model,
                output_excel=not args.no_excel,
                output_json=not args.no_json
            )
        else:
            # 没有参数，显示帮助并进入交互模式
            parser.print_help()
            print("\n没有指定参数，进入交互式模式...")
            interactive_mode()
    
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n错误: {str(e)}")
        if DEBUG_MODE:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

