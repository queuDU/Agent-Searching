"""
LLM客户端 - 复用主项目的DirectLLMClient
"""
import json
import time
from typing import Dict, Any, List, Optional, Union
import requests
from config import (
    OPENROUTER_API_KEY,
    LLM_MODEL_NAME,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
    DEBUG_MODE
)


class DirectLLMClient:
    """
    直接API调用的LLM客户端
    支持OpenRouter API
    """
    
    def __init__(
        self,
        api_key: str = None,
        base_url: str = "https://openrouter.ai/api/v1",
        model_name: str = None,
        temperature: float = None,
        max_tokens: int = None,
        debug_mode: bool = False
    ):
        """初始化LLM客户端"""
        self.api_key = api_key or OPENROUTER_API_KEY
        self.base_url = base_url
        self.model_name = model_name or LLM_MODEL_NAME
        self.temperature = temperature if temperature is not None else LLM_TEMPERATURE
        self.max_tokens = max_tokens or LLM_MAX_TOKENS
        self.debug_mode = debug_mode or DEBUG_MODE
        
        if self.debug_mode:
            print(f"[DirectLLMClient] 初始化完成")
            print(f"  - 模型: {self.model_name}")
            print(f"  - Temperature: {self.temperature}")
            print(f"  - Max Tokens: {self.max_tokens}")
    
    def invoke(self, messages: Union[str, List[Dict[str, str]]], **kwargs) -> str:
        """
        调用LLM API
        
        Args:
            messages: 消息内容，可以是字符串或消息列表
            **kwargs: 额外参数（可覆盖默认配置）
        
        Returns:
            LLM响应内容
        """
        # 标准化消息格式
        if isinstance(messages, str):
            formatted_messages = [{"role": "user", "content": messages}]
        elif isinstance(messages, list):
            formatted_messages = messages
        else:
            raise ValueError(f"不支持的消息格式: {type(messages)}")
        
        # 合并参数
        request_params = {
            "model": kwargs.get("model", self.model_name),
            "messages": formatted_messages,
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens)
        }
        
        # 调用API
        try:
            if self.debug_mode:
                print(f"[DirectLLMClient] 发送请求到 {self.base_url}/chat/completions")
                print(f"  - 模型: {request_params['model']}")
                print(f"  - 消息数: {len(formatted_messages)}")
            
            start_time = time.time()
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://github.com/iron-ore-search",
                    "X-Title": "Iron-Ore-Data-Search"
                },
                json=request_params,
                timeout=kwargs.get("timeout", 300)
            )
            
            elapsed_time = time.time() - start_time
            
            response.raise_for_status()
            result = response.json()
            
            # 提取响应内容
            if "choices" in result and len(result["choices"]) > 0:
                content = result["choices"][0]["message"]["content"]
                
                if self.debug_mode:
                    print(f"[DirectLLMClient] 响应成功 (耗时: {elapsed_time:.2f}秒)")
                    print(f"  - 响应长度: {len(content)} 字符")
                    if "usage" in result:
                        usage = result["usage"]
                        print(f"  - Token使用: {usage.get('total_tokens', 'N/A')}")
                
                return content
            else:
                raise ValueError(f"API响应格式异常: {result}")
                
        except requests.exceptions.RequestException as e:
            error_msg = f"API请求失败: {str(e)}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg += f"\n详细信息: {json.dumps(error_detail, indent=2, ensure_ascii=False)}"
                except:
                    error_msg += f"\n响应内容: {e.response.text}"
            
            if self.debug_mode:
                print(f"[DirectLLMClient] 错误: {error_msg}")
            
            raise RuntimeError(error_msg)
    
    def invoke_with_system(self, system_message: str, user_message: str, **kwargs) -> str:
        """
        使用system和user消息调用LLM
        
        Args:
            system_message: 系统消息
            user_message: 用户消息
            **kwargs: 额外参数
        
        Returns:
            LLM响应内容
        """
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
        ]
        return self.invoke(messages, **kwargs)


def get_llm_client(
    api_key: str = None,
    model_name: str = None,
    temperature: float = None,
    max_tokens: int = None
) -> DirectLLMClient:
    """获取LLM客户端实例"""
    return DirectLLMClient(
        api_key=api_key,
        model_name=model_name,
        temperature=temperature,
        max_tokens=max_tokens
    )

