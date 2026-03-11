"""
通义千问 API 客户端
支持增强重试、指数退避和限流控制
"""

import os
import time
import json
import requests
import base64
import io
from PIL import Image


class QwenAPIClient:
    """通义千问多模态API客户端，支持增强重试和限流"""
    
    def __init__(
        self,
        api_key: str = None,
        model: str = "qwen-vl-max",
        max_retries: int = 5,
        base_delay: float = 2.0,
        max_delay: float = 60.0,
        request_delay: float = 1.0,
        timeout: int = 120
    ):
        """
        初始化API客户端
        
        Args:
            api_key: DashScope API密钥，默认从环境变量DASHSCOPE_API_KEY获取
            model: 模型名称，默认qwen-vl-max
            max_retries: 最大重试次数
            base_delay: 初始重试延迟（秒）
            max_delay: 最大重试延迟（秒）
            request_delay: 请求间隔（秒），用于限流控制
            timeout: 请求超时时间（秒）
        """
        self.api_key = api_key or os.environ.get('DASHSCOPE_API_KEY')
        if not self.api_key:
            raise ValueError("API密钥未设置，请设置DASHSCOPE_API_KEY环境变量或传入api_key参数")
        
        self.api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.model = model
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.request_delay = request_delay
        self.timeout = timeout
        self._last_request_time = 0
    
    def _encode_image(self, image_path: str, target_size: int = 768) -> str:
        """将图片编码为base64字符串"""
        img = Image.open(image_path)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        if target_size > 0:
            img.thumbnail((target_size, target_size))
        
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=85)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    def _prepare_messages(self, inputs: list, image_size: int = 768) -> list:
        """
        准备API请求的消息格式
        
        Args:
            inputs: 输入列表，每项为 {'type': 'text'/'image', 'value': ...}
            image_size: 图片缩放大小
        
        Returns:
            API格式的messages列表
        """
        content = []
        for item in inputs:
            if item['type'] == 'text':
                content.append({'type': 'text', 'text': item['value']})
            elif item['type'] == 'image':
                b64 = self._encode_image(item['value'], target_size=image_size)
                content.append({
                    'type': 'image_url',
                    'image_url': {'url': f'data:image/jpeg;base64,{b64}'}
                })
        
        return [{'role': 'user', 'content': content}]
    
    def _wait_for_rate_limit(self):
        """等待以满足限流要求"""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.request_delay:
            time.sleep(self.request_delay - elapsed)
    
    def _calculate_retry_delay(self, attempt: int, status_code: int = None) -> float:
        """
        计算重试延迟（指数退避）
        
        Args:
            attempt: 当前重试次数
            status_code: HTTP状态码，429/503时延长延迟
        
        Returns:
            延迟秒数
        """
        delay = self.base_delay * (2 ** (attempt - 1))
        
        # 429 (限流) 或 503 (服务不可用) 时延长延迟
        if status_code in (429, 503):
            delay = max(delay, 10.0)
        
        return min(delay, self.max_delay)
    
    def call(
        self,
        inputs: list,
        temperature: float = 0.1,
        max_tokens: int = 1024,
        image_size: int = 768,
        **kwargs
    ) -> tuple:
        """
        调用API并返回结果
        
        Args:
            inputs: 输入列表
            temperature: 温度参数
            max_tokens: 最大输出token数
            image_size: 图片缩放大小
        
        Returns:
            (status_code, answer, raw_response) 元组
            status_code: 0表示成功，其他为HTTP错误码
            answer: 模型回复文本
            raw_response: 原始响应对象
        """
        self._wait_for_rate_limit()
        
        messages = self._prepare_messages(inputs, image_size=image_size)
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        payload = {
            'model': self.model,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature,
            **kwargs
        }
        
        last_exception = None
        last_status_code = None
        
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    data=json.dumps(payload),
                    timeout=self.timeout
                )
                self._last_request_time = time.time()
                
                status_code = response.status_code
                
                # 成功
                if 200 <= status_code < 300:
                    try:
                        resp_data = response.json()
                        answer = resp_data['choices'][0]['message']['content'].strip()
                        return 0, answer, response
                    except (KeyError, IndexError, json.JSONDecodeError) as e:
                        print(f"⚠️ 解析响应失败: {e}")
                        print(f"响应内容: {response.text[:500]}")
                        return status_code, "解析响应失败", response
                
                # 可重试的错误
                if status_code in (429, 500, 502, 503, 504):
                    last_status_code = status_code
                    delay = self._calculate_retry_delay(attempt, status_code)
                    print(f"⚠️ [尝试 {attempt}/{self.max_retries}] HTTP {status_code}, {delay:.1f}秒后重试...")
                    time.sleep(delay)
                    continue
                
                # 不可重试的错误
                print(f"❌ HTTP {status_code}: {response.text[:200]}")
                return status_code, f"API错误: {status_code}", response
                
            except requests.exceptions.Timeout:
                last_exception = "请求超时"
                delay = self._calculate_retry_delay(attempt)
                print(f"⚠️ [尝试 {attempt}/{self.max_retries}] 请求超时, {delay:.1f}秒后重试...")
                time.sleep(delay)
                
            except requests.exceptions.ConnectionError as e:
                last_exception = f"连接错误: {e}"
                delay = self._calculate_retry_delay(attempt)
                print(f"⚠️ [尝试 {attempt}/{self.max_retries}] {last_exception}, {delay:.1f}秒后重试...")
                time.sleep(delay)
                
            except Exception as e:
                last_exception = f"未知错误: {e}"
                print(f"❌ [尝试 {attempt}/{self.max_retries}] {last_exception}")
                if attempt == self.max_retries:
                    raise
                delay = self._calculate_retry_delay(attempt)
                time.sleep(delay)
        
        # 所有重试都失败
        error_msg = f"所有{self.max_retries}次尝试均失败"
        if last_exception:
            error_msg += f": {last_exception}"
        if last_status_code:
            error_msg += f" (最后状态码: {last_status_code})"
        
        return last_status_code or -1, error_msg, None


# 全局客户端实例（延迟初始化）
_client = None


def get_client(**kwargs) -> QwenAPIClient:
    """获取或创建全局API客户端"""
    global _client
    if _client is None or kwargs:
        _client = QwenAPIClient(**kwargs)
    return _client


def qwen_generate(inputs: list, **kwargs) -> tuple:
    """
    便捷函数：调用通义千问API
    
    Args:
        inputs: 输入列表，格式为 [{'type': 'text'/'image', 'value': ...}, ...]
        **kwargs: 传递给QwenAPIClient.call的参数
    
    Returns:
        (status_code, answer, response) 元组
    """
    client = get_client()
    return client.call(inputs, **kwargs)
