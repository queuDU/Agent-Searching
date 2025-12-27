"""
数据版本对比分析脚本（过滤版）
排除"不生产"情况的影响，只对比实际有生产/进口的数据项
"""
import json
import os
import sys
from typing import Dict, List, Any, Optional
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


def is_no_production_value(value: Optional[float], data_type: str) -> bool:
    """
    判断是否为"不生产"的默认值
    
    Args:
        value: 数值
        data_type: 数据类型（grade或price）
    
    Returns:
        是否为默认值
    """
    if value is None:
        return True
    
    if data_type == "grade":
        # 品位小于20%或等于50%（常见默认值）很可能是不生产
        return value < 20 or value == 50.0
    
    elif data_type == "price":
        # 价格过低（<30）或等于某些常见默认值很可能是不生产
        return value < 30 or value in [50.0, 80.0, 100.0]
    
    return False


def should_exclude_item(values: List[Optional[float]], item_key: str, 
                        all_items_values: Dict[str, List[Optional[float]]] = None,
                        country_data_list: List[Dict[str, Any]] = None) -> bool:
    """
    判断某个数据项是否应该被排除
    
    Args:
        values: 三个版本的值列表
        item_key: 数据项键名
        all_items_values: 所有数据项的值（用于联动判断）
        country_data_list: 完整的国家数据（用于检查estimation_flags）
    
    Returns:
        是否应该排除
    """
    # 确定数据类型
    if "grade" in item_key:
        data_type = "grade"
    elif "price" in item_key:
        data_type = "price"
    else:
        return False
    
    # 如果三个版本中至少有2个是"不生产/不存在"状态，则排除
    no_production_count = sum(1 for v in values if is_no_production_value(v, data_type))
    
    # 联动判断1：domestic_price与domestic_grade联动
    if item_key == "domestic_price" and all_items_values:
        grade_values = all_items_values.get("domestic_grade", [])
        grade_no_production = sum(1 for v in grade_values if is_no_production_value(v, "grade"))
        if grade_no_production >= 2:
            return True
    
    # 联动判断2：import_grade_other与import_price_other联动
    if item_key == "import_grade_other" and all_items_values:
        price_values = all_items_values.get("import_price_other", [])
        price_no_import = sum(1 for v in price_values if is_no_production_value(v, "price"))
        if price_no_import >= 2:
            return True
    
    if item_key == "import_price_other" and all_items_values:
        grade_values = all_items_values.get("import_grade_other", [])
        grade_no_import = sum(1 for v in grade_values if is_no_production_value(v, "grade"))
        if grade_no_import >= 2:
            return True
    
    # 高级判断：基于estimation_flags识别估算值
    # 如果三个版本中都标记为估算，且数值差异很大，可能是"不存在"的情况
    if country_data_list and len(country_data_list) == 3:
        estimation_count = 0
        for i, data in enumerate(country_data_list):
            if data and "estimation_flags" in data:
                if data["estimation_flags"].get(item_key, False):
                    estimation_count += 1
        
        # 如果全部都是估算值，且变异系数很大，很可能是"不存在"的情况
        if estimation_count >= 2:
            # 计算变异系数
            valid_values = [v for v in values if v is not None and v > 0]
            if len(valid_values) >= 2:
                try:
                    mean = statistics.mean(valid_values)
                    std = statistics.stdev(valid_values)
                    cv = (std / mean * 100) if mean != 0 else 0
                    # 如果都是估算，且变异系数>50%，可能是不同模型给的随机默认值
                    if cv > 50:
                        return True
                except:
                    pass
    
    return no_production_count >= 2


def calculate_data_variance_filtered(values: List[float], item_key: str, 
                                    all_items_values: Dict[str, List[Optional[float]]] = None,
                                    country_data_list: List[Dict[str, Any]] = None) -> Dict[str, float]:
    """
    计算数据的方差和变异系数（过滤版）
    
    Returns:
        包含均值、标准差、变异系数的字典
    """
    if not values or len(values) < 2:
        return {"mean": 0, "std": 0, "cv": 0, "range": 0, "excluded": True, "reason": "数据不足"}
    
    # 过滤None值
    valid_values = [v for v in values if v is not None]
    
    if len(valid_values) < 2:
        return {"mean": 0, "std": 0, "cv": 0, "range": 0, "excluded": True, "reason": "有效值不足"}
    
    # 判断是否应该排除（不生产/不存在的情况，支持联动判断和高级检测）
    if should_exclude_item(valid_values, item_key, all_items_values, country_data_list):
        return {"mean": 0, "std": 0, "cv": 0, "range": 0, "excluded": True, "reason": "不存在/估算值"}
    
    mean = statistics.mean(valid_values)
    std = statistics.stdev(valid_values)
    cv = (std / mean * 100) if mean != 0 else 0
    value_range = max(valid_values) - min(valid_values)
    
    return {
        "mean": round(mean, 2),
        "std": round(std, 2),
        "cv": round(cv, 2),
        "range": round(value_range, 2),
        "min": round(min(valid_values), 2),
        "max": round(max(valid_values), 2),
        "excluded": False,
        "reason": "有效数据"
    }


def compare_country_data_filtered(country: str, data_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    对比单个国家在不同版本中的数据（过滤版）
    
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
        "data_availability": 0,
        "valid_items_count": 0
    }
    
    total_cv = 0
    valid_items = 0
    available_data_count = 0
    
    # 第一步：收集所有数据项的值
    all_items_values = {}
    for item in data_items:
        values = []
        for data in data_list:
            if country in data["countries"]:
                value = data["countries"][country]["data"].get(item)
                values.append(value)
            else:
                values.append(None)
        all_items_values[item] = values
    
    # 第二步：收集完整的国家数据（用于检查estimation_flags）
    country_data_list = []
    for data in data_list:
        if country in data["countries"]:
            # 数据结构：countries[country]直接包含estimation_flags等字段
            country_data_list.append(data["countries"][country])
        else:
            country_data_list.append(None)
    
    # 第三步：计算统计数据（支持联动判断和高级检测）
    for item in data_items:
        values = all_items_values[item]
        
        # 统计数据可用性
        available_data_count += sum(1 for v in values if v is not None)
        
        stats = calculate_data_variance_filtered(values, item, all_items_values, country_data_list)
        comparison["items"][item] = {
            "values": values,
            "stats": stats
        }
        
        # 只统计未被排除的数据项
        if not stats.get("excluded", False) and stats["cv"] > 0:
            total_cv += stats["cv"]
            valid_items += 1
    
    # 计算总体变异系数（平均值）
    comparison["overall_cv"] = round(total_cv / valid_items, 2) if valid_items > 0 else 0
    comparison["data_availability"] = round(available_data_count / (len(data_items) * 3) * 100, 2)
    comparison["valid_items_count"] = valid_items
    
    return comparison


def main():
    """主函数"""
    print("="*80)
    print("铁矿石数据版本对比分析（过滤版 - 排除不生产国家的影响）")
    print("="*80)
    
    # 查找output目录中的JSON文件
    output_dir = "output"
    json_files = sorted([f for f in os.listdir(output_dir) if f.endswith('.json')])
    
    if len(json_files) < 2:
        print(f"错误: 在{output_dir}目录中找到的JSON文件少于2个")
        return
    
    # 使用最新的3个JSON文件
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
    print(f"对比 {len(json_files)} 个版本的数据")
    print(f"\n⚠️ 注意: 本次分析会自动排除\"不存在\"情况的影响")
    print(f"   - 自产品位<20%或=50%（常见默认值）会被排除")
    print(f"   - 自产价格<30或等于常见默认值会被排除")
    print(f"   - domestic_price与domestic_grade联动判断")
    print(f"   - import_price_other与import_grade_other联动判断")
    print(f"   - 识别全部为估算且变异系数>50%的数据项（不同模型的随机默认值）")
    print(f"   - 只对比真实存在的数据项\n")
    
    # 对比每个国家
    comparisons = []
    for country in all_countries:
        comparison = compare_country_data_filtered(country, data_list)
        comparisons.append(comparison)
    
    # 按总体变异系数排序（从小到大）
    # 只排序有效数据项>0的国家
    comparisons_with_data = [c for c in comparisons if c["valid_items_count"] > 0]
    comparisons_no_data = [c for c in comparisons if c["valid_items_count"] == 0]
    
    comparisons_with_data.sort(key=lambda x: x["overall_cv"])
    
    # 输出结果
    print("="*80)
    print("对比结果（按数据一致性排序，已排除不生产国家的影响）")
    print("="*80)
    print(f"\n{'排名':<6} {'国家':<15} {'整体变异系数':<15} {'有效数据项':<12} {'评级':<10}")
    print("-"*80)
    
    for i, comp in enumerate(comparisons_with_data, 1):
        cv = comp["overall_cv"]
        valid_count = comp["valid_items_count"]
        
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
        
        print(f"{i:<6} {comp['country']:<15} {cv:<15.2f} {valid_count:<12} {rating:<10}")
    
    # 显示被排除的国家
    if comparisons_no_data:
        print(f"\n以下国家没有有效数据项（可能不生产铁矿石）:")
        for comp in comparisons_no_data:
            print(f"  - {comp['country']}")
    
    # 详细分析前10名
    print("\n"+"="*80)
    print("数据一致性最好的国家详细分析（前10名）")
    print("="*80)
    
    for i, comp in enumerate(comparisons_with_data[:10], 1):
        print(f"\n{i}. {comp['country']} (整体变异系数: {comp['overall_cv']:.2f}%, 有效数据项: {comp['valid_items_count']})")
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
            
            # 如果被排除，跳过并显示原因
            if stats.get("excluded", False):
                reason = stats.get("reason", "不生产")
                print(f"  {item_name:<30} [已排除 - {reason}]")
                continue
            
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
    if len(comparisons_with_data) > 5:
        print("\n"+"="*80)
        print("数据差异最大的国家（后5名）")
        print("="*80)
        
        for i, comp in enumerate(comparisons_with_data[-5:], len(comparisons_with_data)-4):
            print(f"\n{i}. {comp['country']} (整体变异系数: {comp['overall_cv']:.2f}%)")
            print(f"   有效数据项: {comp['valid_items_count']}")
            print(f"   说明: 不同模型对该国数据的判断存在较大差异，建议人工核实")
    
    # 生成总结
    print("\n"+"="*80)
    print("总结与建议")
    print("="*80)
    
    excellent = sum(1 for c in comparisons_with_data if c["overall_cv"] < 5)
    good = sum(1 for c in comparisons_with_data if 5 <= c["overall_cv"] < 10)
    fair = sum(1 for c in comparisons_with_data if 10 <= c["overall_cv"] < 20)
    poor = sum(1 for c in comparisons_with_data if c["overall_cv"] >= 20)
    
    print(f"\n数据一致性统计（有效国家: {len(comparisons_with_data)}个）:")
    print(f"  优秀（变异系数<5%）:    {excellent} 个国家 ⭐⭐⭐⭐⭐")
    print(f"  良好（变异系数5-10%）:   {good} 个国家 ⭐⭐⭐⭐")
    print(f"  一般（变异系数10-20%）:  {fair} 个国家 ⭐⭐⭐")
    print(f"  较差（变异系数≥20%）:    {poor} 个国家 ⭐⭐")
    
    print(f"\n被排除的国家: {len(comparisons_no_data)} 个（不生产铁矿石或数据缺失）")
    
    print(f"\n与未过滤版本的对比:")
    print(f"  - 过滤前: 所有国家都参与对比，包含\"不生产\"的默认值")
    print(f"  - 过滤后: 只对比实际生产/进口的数据，更准确反映模型一致性")
    
    print(f"\n建议:")
    print(f"  1. 优秀和良好的国家（共{excellent+good}个）数据可信度最高")
    print(f"  2. 这些国家的数据在排除\"不生产\"影响后仍然保持高度一致")
    print(f"  3. 对于较差的国家，建议结合多个模型结果和人工验证")
    
    # 导出详细对比到Excel
    try:
        import pandas as pd
        
        # 准备导出数据
        export_rows = []
        for comp in comparisons_with_data:
            row = {
                "国家": comp["country"],
                "整体变异系数(%)": comp["overall_cv"],
                "有效数据项数量": comp["valid_items_count"],
                "数据完整度(%)": comp["data_availability"]
            }
            
            # 添加各数据项
            for item_key, item_data in comp["items"].items():
                values = item_data["values"]
                stats = item_data["stats"]
                
                if stats.get("excluded", False):
                    row[f"{item_key}_状态"] = "已排除"
                    continue
                
                row[f"{item_key}_版本1"] = values[0] if len(values) > 0 else None
                row[f"{item_key}_版本2"] = values[1] if len(values) > 1 else None
                row[f"{item_key}_版本3"] = values[2] if len(values) > 2 else None
                row[f"{item_key}_均值"] = stats["mean"]
                row[f"{item_key}_变异系数(%)"] = stats["cv"]
                row[f"{item_key}_状态"] = "有效"
            
            export_rows.append(row)
        
        df = pd.DataFrame(export_rows)
        output_file = os.path.join(output_dir, "comparison_report_filtered.xlsx")
        df.to_excel(output_file, index=False)
        print(f"\n✓ 详细对比报告（过滤版）已导出到: {output_file}")
        
    except ImportError:
        print(f"\n提示: 安装pandas可以导出详细的Excel对比报告")
    
    print("\n"+"="*80)


if __name__ == "__main__":
    main()

