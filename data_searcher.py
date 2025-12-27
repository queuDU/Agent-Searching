"""
铁矿石数据搜索器 - 利用LLM进行智能数据搜索和整理
"""
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
from llm_client import DirectLLMClient
from config import (
    SEARCH_CONFIG,
    DATA_ITEMS,
    ESTIMATION_RULES,
    DEBUG_MODE,
    VERBOSE_OUTPUT
)


class IronOreDataSearcher:
    """铁矿石数据搜索器"""
    
    def __init__(self, llm_client: DirectLLMClient):
        """
        初始化数据搜索器
        
        Args:
            llm_client: LLM客户端实例
        """
        self.llm = llm_client
        self.debug_mode = DEBUG_MODE
        self.verbose = VERBOSE_OUTPUT
        
        if self.debug_mode:
            print("[IronOreDataSearcher] 初始化完成")
    
    def search_country_data(self, country: str, year: int = None) -> Dict[str, Any]:
        """
        搜索单个国家的铁矿石数据
        
        Args:
            country: 国家名称
            year: 年份（默认使用配置中的默认年份）
        
        Returns:
            包含所有数据项的字典
        """
        if year is None:
            year = SEARCH_CONFIG["default_year"]
        
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"正在搜索: {country} ({year}年)")
            print(f"{'='*60}")
        
        result = {
            "country": country,
            "year": year,
            "timestamp": datetime.now().isoformat(),
            "data": {},
            "metadata": {
                "search_status": "pending",
                "confidence_scores": {},
                "data_sources": {},
                "estimation_flags": {},
                "source_countries": {},  # 第三国进口来源国家标注
                "source_links": {},  # 信源链接
                "notes": []
            }
        }
        
        try:
            # 构建搜索提示词
            search_prompt = self._build_search_prompt(country, year)
            
            # 调用LLM进行数据搜索
            if self.verbose:
                print(f"[{country}] 调用LLM进行数据搜索...")
            
            llm_response = self.llm.invoke_with_system(
                system_message=self._get_system_message(),
                user_message=search_prompt,
                timeout=SEARCH_CONFIG["timeout"]
            )
            
            # 解析LLM响应
            parsed_data = self._parse_llm_response(llm_response, country, year)
            
            # 合并结果
            result["data"] = parsed_data.get("data", {})
            result["metadata"]["confidence_scores"] = parsed_data.get("confidence_scores", {})
            result["metadata"]["data_sources"] = parsed_data.get("sources", {})
            result["metadata"]["estimation_flags"] = parsed_data.get("estimation_flags", {})
            result["metadata"]["source_countries"] = parsed_data.get("source_countries", {})  # 第三国来源
            result["metadata"]["source_links"] = parsed_data.get("source_links", {})  # 信源链接
            result["metadata"]["notes"] = parsed_data.get("notes", [])
            result["metadata"]["search_status"] = "success"
            
            # 验证和估算缺失数据
            result = self._validate_and_estimate(result)
            
            if self.verbose:
                print(f"[{country}] 数据搜索完成")
                self._print_result_summary(result)
            
        except Exception as e:
            error_msg = f"搜索失败: {str(e)}"
            result["metadata"]["search_status"] = "error"
            result["metadata"]["notes"].append(error_msg)
            
            if self.debug_mode:
                print(f"[{country}] 错误: {error_msg}")
        
        return result
    
    def search_multiple_countries(
        self, 
        countries: List[str], 
        year: int = None
    ) -> List[Dict[str, Any]]:
        """
        批量搜索多个国家的数据
        
        Args:
            countries: 国家列表
            year: 年份
        
        Returns:
            结果列表
        """
        if self.verbose:
            print(f"\n开始批量搜索 {len(countries)} 个国家的数据...")
        
        results = []
        for i, country in enumerate(countries):
            if self.verbose:
                print(f"\n进度: [{i+1}/{len(countries)}]")
            
            result = self.search_country_data(country, year)
            results.append(result)
            
            # 添加延迟以避免API限流
            if i < len(countries) - 1:
                time.sleep(1)
        
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"批量搜索完成! 共处理 {len(countries)} 个国家")
            print(f"{'='*60}")
        
        return results
    
    def _get_system_message(self) -> str:
        """获取系统提示词"""
        return """你是一个专业的铁矿石行业数据分析师。你的任务是搜索和整理各国的铁矿石相关数据。

你需要提供准确、可靠的数据，并注明数据来源。如果某些数据缺失或不可用，你需要：
1. 明确说明数据缺失
2. 基于行业知识进行合理估算
3. 说明估算方法和假设

请以JSON格式返回结果，包含以下字段：
- data: 包含所有数据项的对象
- confidence_scores: 每个数据项的置信度（0-1）
- sources: 数据来源说明
- estimation_flags: 标记哪些数据是估算的
- source_countries: 第三国进口时标注来源国家（如从南非、加拿大、瑞典等进口）
- source_links: 数据来源的可访问链接（URL）⭐重要
- notes: 额外说明和注释

⚠️ **重要规则 - 默认值统一为0**：
如果某个数据项不存在、无意义或该国不生产/不进口，请将数值设为 0（而不是其他默认值）。
例如：
- 如果该国不生产铁矿石：domestic_grade=0, domestic_price=0
- 如果该国不从某个国家进口：对应的import_price=0
- 如果没有第三国进口：import_price_other=0, import_grade_other=0

注意：
1. 所有价格必须转换为美元计价
2. 品位指铁含量百分比
3. 进口价格指到岸价格(CIF)
4. 如果该国不从某个国家进口，数值设为0并在notes中说明
5. 如果该国主要从澳大利亚/巴西以外的国家进口铁矿石，请在source_countries中标注来源国家
6. **必须提供信源链接**：对于每个数据项，请在source_links中提供可以访问的网页链接（如政府网站、统计局、行业报告、新闻报道等）
7. **统一默认值为0**：避免使用50、80、100等随意的默认值，统一使用0表示"不存在/无数据"""
    
    def _build_search_prompt(self, country: str, year: int) -> str:
        """
        构建搜索提示词
        
        Args:
            country: 国家名称
            year: 年份
        
        Returns:
            提示词字符串
        """
        data_items_desc = "\n".join([
            f"- {key}: {item['name']} (单位: {item['unit']}) - {item['description']}"
            for key, item in DATA_ITEMS.items()
        ])
        
        prompt = f"""请搜索和整理以下国家的铁矿石相关数据：

国家: {country}
年份: {year}

需要收集的数据项：
{data_items_desc}

要求：
1. 尽可能找到官方或权威来源的数据
2. 如果找不到{year}年的数据，可以使用最近年份的数据，并注明
3. 对于缺失的数据，请基于以下信息进行估算：
   - 全球铁矿石价格基准（普氏指数等）
   - 该国的地理位置和运输成本
   - 该国的矿产资源状况
   - 区域内类似国家的数据

4. 如果该国不从澳大利亚或巴西进口铁矿石，请：
   - 说明实际情况
   - 基于全球市场价格和运输成本估算到岸价格
   - 在notes中说明估算理由

5. 对于自产铁矿石，如果该国没有生产，请在notes中说明

6. **重要：第三国进口情况**
   - 如果该国主要从澳大利亚/巴西以外的国家进口铁矿石（如南非、加拿大、瑞典、印度、智利等）
   - 请在import_price_other和import_grade_other字段中填写该第三国的进口价格和品位
   - 必须在source_countries中标注该第三国的名称
   - 常见的第三国铁矿石出口国：南非、加拿大、瑞典、智利、印度、秘鲁、毛里塔尼亚、利比里亚等
   - 如果没有第三国进口，将import_price_other和import_grade_other设为0

7. ⚠️ **统一默认值规则**：
   - 所有"不存在/无意义"的数据项必须设为 0
   - 不要使用50、80、100等随机默认值
   - 在notes中说明为什么某些数据为0

请以JSON格式返回结果。示例格式：

示例1（该国生产铁矿石且有进口）：
{{
    "data": {{
        "domestic_grade": 58.5,
        "domestic_price": 75.2,
        "import_price_australia": 120.5,
        "import_price_brazil": 118.3,
        "import_price_other": 95.0,
        "import_grade_other": 62.0
    }},
    "confidence_scores": {{
        "domestic_grade": 0.9,
        "domestic_price": 0.85,
        "import_price_australia": 0.95,
        "import_price_brazil": 0.6,
        "import_price_other": 0.8,
        "import_grade_other": 0.85
    }},
    "sources": {{
        "domestic_grade": "国家矿产资源局2023年报",
        "domestic_price": "国内矿业协会统计",
        "import_price_australia": "海关进口数据",
        "import_price_brazil": "基于澳矿价格估算（该国不从巴西进口）",
        "import_price_other": "从南非进口的铁矿石价格（海关数据）",
        "import_grade_other": "南非铁矿石平均品位"
    }},
    "estimation_flags": {{
        "domestic_grade": false,
        "domestic_price": false,
        "import_price_australia": false,
        "import_price_brazil": true,
        "import_price_other": false,
        "import_grade_other": false
    }},
    "source_countries": {{
        "import_price_other": "南非",
        "import_grade_other": "南非"
    }},
    "source_links": {{
        "domestic_grade": "https://www.example-gov.com/minerals/report-2023.pdf",
        "domestic_price": "https://www.mining-association.com/statistics/2023",
        "import_price_australia": "https://customs.example.com/trade-data/iron-ore",
        "import_price_brazil": "",
        "import_price_other": "https://customs.example.com/imports/south-africa",
        "import_grade_other": "https://www.southafrica-minerals.com/iron-ore-quality"
    }},
    "notes": [
        "{country}不从巴西进口铁矿石，价格基于澳矿价格和运费差异估算",
        "国内矿平均品位较低，主要依赖进口",
        "该国还从南非进口铁矿石，约占进口总量的15%"
    ]
}}

示例2（该国不生产铁矿石，仅进口）：
{{
    "data": {{
        "domestic_grade": 0,
        "domestic_price": 0,
        "import_price_australia": 120.5,
        "import_price_brazil": 118.3,
        "import_price_other": 0,
        "import_grade_other": 0
    }},
    "notes": [
        "该国不生产铁矿石，domestic_grade和domestic_price设为0",
        "该国不从第三国进口，import_price_other和import_grade_other设为0"
    ]
}}

**重要提示**：
- 请尽可能提供真实可访问的URL链接
- 链接可以是：政府统计网站、海关数据平台、行业协会报告、新闻报道、研究机构发布等
- 如果某个数据是估算的，source_links可以为空字符串""
- 优先提供官方或权威来源的链接
- ⚠️ 所有"不存在/无意义"的数据必须设为0，不要使用其他默认值

请开始搜索和分析。"""
        
        return prompt
    
    def _parse_llm_response(
        self, 
        response: str, 
        country: str, 
        year: int
    ) -> Dict[str, Any]:
        """
        解析LLM响应
        
        Args:
            response: LLM响应字符串
            country: 国家名称
            year: 年份
        
        Returns:
            解析后的数据字典
        """
        try:
            # 尝试提取JSON内容
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                if self.debug_mode:
                    print(f"[{country}] 成功解析JSON响应")
                
                return parsed
            else:
                raise ValueError("响应中未找到有效的JSON内容")
        
        except Exception as e:
            if self.debug_mode:
                print(f"[{country}] JSON解析失败: {str(e)}")
                print(f"原始响应: {response[:500]}...")
            
            # 返回空结构
            return {
                "data": {},
                "confidence_scores": {},
                "sources": {},
                "estimation_flags": {},
                "notes": [f"解析LLM响应失败: {str(e)}"]
            }
    
    def _validate_and_estimate(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证数据并估算缺失值
        
        Args:
            result: 搜索结果字典
        
        Returns:
            验证和补充后的结果
        """
        country = result["country"]
        data = result["data"]
        metadata = result["metadata"]
        
        # 检查每个数据项
        for key, item_config in DATA_ITEMS.items():
            if key not in data or data[key] is None:
                # 数据缺失，尝试估算
                if SEARCH_CONFIG["enable_estimation"]:
                    estimated_value = self._estimate_missing_value(
                        key, country, data, metadata
                    )
                    if estimated_value is not None:
                        data[key] = estimated_value
                        metadata["estimation_flags"][key] = True
                        metadata["notes"].append(
                            f"{item_config['name']}缺失，已使用规则进行估算"
                        )
                else:
                    data[key] = None
                    metadata["notes"].append(
                        f"{item_config['name']}数据缺失"
                    )
            else:
                # 验证数据范围
                value = data[key]
                typical_range = item_config.get("typical_range", [])
                
                if typical_range and len(typical_range) == 2:
                    min_val, max_val = typical_range
                    if not (min_val <= value <= max_val):
                        metadata["notes"].append(
                            f"警告: {item_config['name']}值({value})超出典型范围[{min_val}, {max_val}]"
                        )
        
        return result
    
    def _estimate_missing_value(
        self,
        data_key: str,
        country: str,
        existing_data: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Optional[float]:
        """
        估算缺失的数据值
        
        Args:
            data_key: 数据键
            country: 国家名称
            existing_data: 已有数据
            metadata: 元数据
        
        Returns:
            估算值，如果无法估算则返回None
        """
        # 这里实现简单的估算逻辑
        # 在实际应用中，可以基于更复杂的规则或再次调用LLM
        
        if data_key == "domestic_grade":
            # 默认中等品位
            return 50.0
        
        elif data_key == "domestic_price":
            # 基于进口价格估算（通常略低）
            if "import_price_australia" in existing_data:
                return existing_data["import_price_australia"] * 0.85
            return 80.0  # 默认值
        
        elif data_key == "import_price_australia":
            # 使用全球基准价格
            return 110.0
        
        elif data_key == "import_price_brazil":
            # 基于澳矿价格估算（通常相近或略高）
            if "import_price_australia" in existing_data:
                return existing_data["import_price_australia"] * 1.02
            return 112.0
        
        elif data_key == "import_price_other":
            # 第三国进口价格估算（通常介于澳矿和国内矿之间）
            if "import_price_australia" in existing_data:
                return existing_data["import_price_australia"] * 0.95
            return 105.0
        
        elif data_key == "import_grade_other":
            # 第三国进口品位估算（通常中等偏上）
            return 58.0
        
        return None
    
    def _print_result_summary(self, result: Dict[str, Any]):
        """打印结果摘要"""
        print(f"\n--- {result['country']} 数据摘要 ---")
        
        for key, value in result["data"].items():
            item_name = DATA_ITEMS[key]["name"]
            unit = DATA_ITEMS[key]["unit"]
            is_estimated = result["metadata"]["estimation_flags"].get(key, False)
            confidence = result["metadata"]["confidence_scores"].get(key, 0)
            source_country = result["metadata"]["source_countries"].get(key, "")
            source_link = result["metadata"]["source_links"].get(key, "")
            
            status = "✓" if value is not None else "✗"
            est_flag = " [估算]" if is_estimated else ""
            conf_str = f" (置信度: {confidence:.2f})" if confidence > 0 else ""
            source_str = f" [来源: {source_country}]" if source_country else ""
            
            print(f"{status} {item_name}: {value} {unit}{est_flag}{conf_str}{source_str}")
            if source_link:
                print(f"    🔗 信源: {source_link}")
        
        if result["metadata"]["notes"]:
            print("\n备注:")
            for note in result["metadata"]["notes"]:
                print(f"  - {note}")
        
        print("-" * 40)


class DataExporter:
    """数据导出器"""
    
    @staticmethod
    def export_to_dict(results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        导出为字典格式
        
        Args:
            results: 搜索结果列表
        
        Returns:
            格式化的字典
        """
        export_data = {
            "metadata": {
                "export_time": datetime.now().isoformat(),
                "total_countries": len(results),
                "data_items": list(DATA_ITEMS.keys())
            },
            "countries": {}
        }
        
        for result in results:
            country = result["country"]
            export_data["countries"][country] = {
                "year": result["year"],
                "data": result["data"],
                "confidence_scores": result["metadata"]["confidence_scores"],
                "data_sources": result["metadata"]["data_sources"],
                "estimation_flags": result["metadata"]["estimation_flags"],
                "source_countries": result["metadata"]["source_countries"],  # 第三国来源
                "source_links": result["metadata"]["source_links"],  # 信源链接
                "notes": result["metadata"]["notes"]
            }
        
        return export_data
    
    @staticmethod
    def export_to_json(results: List[Dict[str, Any]], filepath: str):
        """导出为JSON文件"""
        export_data = DataExporter.export_to_dict(results)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n数据已导出到JSON文件: {filepath}")
    
    @staticmethod
    def export_to_excel(results: List[Dict[str, Any]], filepath: str):
        """
        导出为Excel文件
        
        Args:
            results: 搜索结果列表
            filepath: 输出文件路径
        """
        try:
            import pandas as pd
            
            # 准备数据行
            rows = []
            for result in results:
                row = {
                    "国家": result["country"],
                    "年份": result["year"],
                    "搜索状态": result["metadata"]["search_status"]
                }
                
                # 添加数据项
                for key, item_config in DATA_ITEMS.items():
                    value = result["data"].get(key)
                    is_estimated = result["metadata"]["estimation_flags"].get(key, False)
                    confidence = result["metadata"]["confidence_scores"].get(key, 0)
                    source = result["metadata"]["data_sources"].get(key, "")
                    source_country = result["metadata"]["source_countries"].get(key, "")
                    source_link = result["metadata"]["source_links"].get(key, "")
                    
                    row[item_config["name"]] = value
                    row[f"{item_config['name']}_是否估算"] = "是" if is_estimated else "否"
                    row[f"{item_config['name']}_置信度"] = confidence
                    row[f"{item_config['name']}_来源"] = source
                    row[f"{item_config['name']}_信源链接"] = source_link
                    
                    # 如果是第三国进口，添加来源国家列
                    if item_config.get("requires_source_country", False) and source_country:
                        row[f"{item_config['name']}_来源国家"] = source_country
                
                # 添加备注
                row["备注"] = "; ".join(result["metadata"]["notes"])
                
                rows.append(row)
            
            # 创建DataFrame
            df = pd.DataFrame(rows)
            
            # 导出到Excel
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='铁矿石数据', index=False)
                
                # 格式化工作表
                workbook = writer.book
                worksheet = writer.sheets['铁矿石数据']
                
                # 自动调整列宽
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"\n数据已导出到Excel文件: {filepath}")
            
        except ImportError:
            print("\n警告: 缺少pandas或openpyxl库，无法导出Excel文件")
            print("请运行: pip install pandas openpyxl")

