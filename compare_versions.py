"""
数据版本对比分析脚本
对比不同LLM模型生成的铁矿石数据
"""
import json
import os
import sys
from typing import Dict, List, Any
import statistics

# 设置Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def load_json_data(filepath: str) -> Dict[str, Any]:
    """加载JSON数据文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def calculate_data_variance(values: List[float]) -> Dict[str, float]:
    """
    计算数据的方差和变异系数
    
    Returns:
        包含均值、标准差、变异系数的字典
    """
    if not values or len(values) < 2:
        return {"mean": 0, "std": 0, "cv": 0, "range": 0}
    
    # 过滤None值
    valid_values = [v for v in values if v is not None]
    
    if len(valid_values) < 2:
        return {"mean": 0, "std": 0, "cv": 0, "range": 0}
    
    mean = statistics.mean(valid_values)
    std = statistics.stdev(valid_values)
    cv = (std / mean * 100) if mean != 0 else 0  # 变异系数（百分比）
    value_range = max(valid_values) - min(valid_values)
    
    return {
        "mean": round(mean, 2),
        "std": round(std, 2),
        "cv": round(cv, 2),  # 变异系数
        "range": round(value_range, 2),
        "min": round(min(valid_values), 2),
        "max": round(max(valid_values), 2)
    }


def compare_country_data(country: str, data_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    对比单个国家在不同版本中的数据
    
    Args:
        country: 国家名称
        data_list: 三个版本的数据字典列表
    
    Returns:
        对比结果
    """
    data_items = [
        "domestic_grade",
        "domestic_price", 
        "import_price_australia",
        "import_price_brazil",
        "import_price_other",
        "import_grade_other"
    ]
    
    comparison = {
        "country": country,
        "items": {},
        "overall_cv": 0,
        "data_availability": 0
    }
    
    total_cv = 0
    valid_items = 0
    available_data_count = 0
    
    for item in data_items:
        values = []
        for data in data_list:
            if country in data["countries"]:
                value = data["countries"][country]["data"].get(item)
                values.append(value)
            else:
                values.append(None)
        
        # 统计数据可用性
        available_data_count += sum(1 for v in values if v is not None)
        
        stats = calculate_data_variance(values)
        comparison["items"][item] = {
            "values": values,
            "stats": stats
        }
        
        if stats["cv"] > 0:
            total_cv += stats["cv"]
            valid_items += 1
    
    # 计算总体变异系数（平均值）
    comparison["overall_cv"] = round(total_cv / valid_items, 2) if valid_items > 0 else 0
    comparison["data_availability"] = round(available_data_count / (len(data_items) * 3) * 100, 2)
    
    return comparison


def main():
    """主函数"""
    print("="*80)
    print("铁矿石数据版本对比分析")
    print("="*80)
    
    # 查找output目录中的JSON文件
    output_dir = "output"
    json_files = sorted([f for f in os.listdir(output_dir) if f.endswith('.json')])
    
    if len(json_files) < 2:
        print(f"错误: 在{output_dir}目录中找到的JSON文件少于2个")
        return
    
    # 使用最新的3个JSON文件（如果有超过3个）
    json_files = json_files[-3:] if len(json_files) >= 3 else json_files
    
    print(f"\n对比的文件:")
    for i, f in enumerate(json_files, 1):
        print(f"  版本{i}: {f}")
    
    # 加载数据
    data_list = []
    for f in json_files:
        filepath = os.path.join(output_dir, f)
        data_list.append(load_json_data(filepath))
    
    # 获取所有国家列表
    all_countries = set()
    for data in data_list:
        all_countries.update(data["countries"].keys())
    
    all_countries = sorted(list(all_countries))
    
    print(f"\n共找到 {len(all_countries)} 个国家")
    print(f"对比 {len(json_files)} 个版本的数据\n")
    
    # 对比每个国家
    comparisons = []
    for country in all_countries:
        comparison = compare_country_data(country, data_list)
        comparisons.append(comparison)
    
    # 按总体变异系数排序（从小到大）
    comparisons.sort(key=lambda x: x["overall_cv"])
    
    # 输出结果
    print("="*80)
    print("对比结果（按数据一致性排序，变异系数越小表示差异越小）")
    print("="*80)
    print(f"\n{'排名':<6} {'国家':<15} {'整体变异系数':<15} {'数据完整度':<12} {'评级':<10}")
    print("-"*80)
    
    for i, comp in enumerate(comparisons, 1):
        cv = comp["overall_cv"]
        availability = comp["data_availability"]
        
        # 评级系统
        if cv < 5:
            rating = "优秀 ⭐⭐⭐⭐⭐"
        elif cv < 10:
            rating = "良好 ⭐⭐⭐⭐"
        elif cv < 20:
            rating = "一般 ⭐⭐⭐"
        elif cv < 40:
            rating = "较差 ⭐⭐"
        else:
            rating = "差 ⭐"
        
        print(f"{i:<6} {comp['country']:<15} {cv:<15.2f} {availability:<12.1f}% {rating:<10}")
    
    # 详细分析前10名（数据一致性最好的）
    print("\n"+"="*80)
    print("数据一致性最好的国家详细分析（前10名）")
    print("="*80)
    
    for i, comp in enumerate(comparisons[:10], 1):
        print(f"\n{i}. {comp['country']} (整体变异系数: {comp['overall_cv']:.2f}%)")
        print("-"*60)
        
        item_names = {
            "domestic_grade": "自产铁矿石品位(%)",
            "domestic_price": "自产铁矿石价格(USD/吨)",
            "import_price_australia": "澳大利亚进口价格(USD/吨)",
            "import_price_brazil": "巴西进口价格(USD/吨)",
            "import_price_other": "第三国进口价格(USD/吨)",
            "import_grade_other": "第三国进口品位(%)"
        }
        
        for item_key, item_data in comp["items"].items():
            values = item_data["values"]
            stats = item_data["stats"]
            item_name = item_names.get(item_key, item_key)
            
            # 格式化数值
            val_str = " | ".join([f"{v:.1f}" if v is not None else "N/A" for v in values])
            
            cv_indicator = ""
            if stats["cv"] < 5:
                cv_indicator = "✓ 一致性优秀"
            elif stats["cv"] < 10:
                cv_indicator = "✓ 一致性良好"
            elif stats["cv"] < 20:
                cv_indicator = "○ 一致性一般"
            else:
                cv_indicator = "✗ 差异较大"
            
            print(f"  {item_name:<30}")
            print(f"    版本数据: {val_str}")
            if stats["mean"] > 0:
                print(f"    统计: 均值={stats['mean']:.1f}, 标准差={stats['std']:.1f}, 变异系数={stats['cv']:.1f}% {cv_indicator}")
    
    # 数据差异最大的国家
    print("\n"+"="*80)
    print("数据差异最大的国家（后5名）")
    print("="*80)
    
    for i, comp in enumerate(comparisons[-5:], len(comparisons)-4):
        print(f"\n{i}. {comp['country']} (整体变异系数: {comp['overall_cv']:.2f}%)")
        print(f"   数据完整度: {comp['data_availability']:.1f}%")
        print(f"   说明: 不同模型对该国数据的判断存在较大差异，建议人工核实")
    
    # 生成总结
    print("\n"+"="*80)
    print("总结与建议")
    print("="*80)
    
    excellent = sum(1 for c in comparisons if c["overall_cv"] < 5)
    good = sum(1 for c in comparisons if 5 <= c["overall_cv"] < 10)
    fair = sum(1 for c in comparisons if 10 <= c["overall_cv"] < 20)
    poor = sum(1 for c in comparisons if c["overall_cv"] >= 20)
    
    print(f"\n数据一致性统计:")
    print(f"  优秀（变异系数<5%）:    {excellent} 个国家")
    print(f"  良好（变异系数5-10%）:   {good} 个国家")
    print(f"  一般（变异系数10-20%）:  {fair} 个国家")
    print(f"  较差（变异系数≥20%）:    {poor} 个国家")
    
    print(f"\n建议:")
    print(f"  1. 优秀和良好的国家（共{excellent+good}个）数据可信度较高，三个模型结果相近")
    print(f"  2. 一般的国家（{fair}个）建议查看具体数据项，部分项可能存在差异")
    print(f"  3. 较差的国家（{poor}个）建议人工核实，不同模型结果差异较大")
    
    # 导出详细对比到CSV（如果有pandas）
    try:
        import pandas as pd
        
        # 准备导出数据
        export_rows = []
        for comp in comparisons:
            row = {
                "国家": comp["country"],
                "整体变异系数(%)": comp["overall_cv"],
                "数据完整度(%)": comp["data_availability"]
            }
            
            # 添加各数据项
            for item_key, item_data in comp["items"].items():
                values = item_data["values"]
                stats = item_data["stats"]
                
                row[f"{item_key}_版本1"] = values[0] if len(values) > 0 else None
                row[f"{item_key}_版本2"] = values[1] if len(values) > 1 else None
                row[f"{item_key}_版本3"] = values[2] if len(values) > 2 else None
                row[f"{item_key}_均值"] = stats["mean"]
                row[f"{item_key}_变异系数(%)"] = stats["cv"]
            
            export_rows.append(row)
        
        df = pd.DataFrame(export_rows)
        output_file = os.path.join(output_dir, "comparison_report.xlsx")
        df.to_excel(output_file, index=False)
        print(f"\n✓ 详细对比报告已导出到: {output_file}")
        
    except ImportError:
        print(f"\n提示: 安装pandas可以导出详细的Excel对比报告")
    
    print("\n"+"="*80)


if __name__ == "__main__":
    main()

