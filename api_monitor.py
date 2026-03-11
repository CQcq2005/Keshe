"""
API调用优化和监控工具
"""
import time
import pandas as pd
from typing import Dict, List
import json

class APIMonitor:
    """监控API调用情况"""
    
    def __init__(self):
        self.calls = []
        self.errors = []
        self.start_time = None
    
    def start(self):
        """开始监控"""
        self.start_time = time.time()
        self.calls = []
        self.errors = []
    
    def log_call(self, success: bool, tokens: int = 0, latency: float = 0, error_msg: str = None):
        """记录一次API调用"""
        self.calls.append({
            'timestamp': time.time(),
            'success': success,
            'tokens': tokens,
            'latency': latency,
            'error': error_msg
        })
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        if not self.calls:
            return {}
        
        total = len(self.calls)
        success = sum(1 for c in self.calls if c['success'])
        failed = total - success
        total_tokens = sum(c['tokens'] for c in self.calls)
        avg_latency = sum(c['latency'] for c in self.calls) / total
        
        elapsed = time.time() - self.start_time if self.start_time else 0
        
        return {
            'total_calls': total,
            'success': success,
            'failed': failed,
            'success_rate': success / total if total > 0 else 0,
            'total_tokens': total_tokens,
            'avg_tokens_per_call': total_tokens / success if success > 0 else 0,
            'avg_latency': avg_latency,
            'elapsed_time': elapsed,
            'calls_per_minute': total / (elapsed / 60) if elapsed > 0 else 0,
        }
    
    def print_stats(self):
        """打印统计信息"""
        stats = self.get_stats()
        if not stats:
            print("📊 暂无API调用记录")
            return
        
        print("\n" + "=" * 60)
        print("📊 API调用统计")
        print("=" * 60)
        print(f"总调用次数:     {stats['total_calls']}")
        print(f"成功:           {stats['success']}")
        print(f"失败:           {stats['failed']}")
        print(f"成功率:         {stats['success_rate']:.2%}")
        print(f"总Token数:      {stats['total_tokens']:,}")
        print(f"平均每次Token:  {stats['avg_tokens_per_call']:.0f}")
        print(f"平均延迟:       {stats['avg_latency']:.2f}秒")
        print(f"总耗时:         {stats['elapsed_time']/60:.2f}分钟")
        print(f"调用频率:       {stats['calls_per_minute']:.2f}次/分钟")
        print("=" * 60)


def check_api_limits():
    """检查API限制和建议"""
    print("\n" + "=" * 70)
    print("🔍 Qwen-VL-Max API 使用限制和建议")
    print("=" * 70)
    
    print("\n📋 官方限制:")
    print("  - RPM (每分钟请求数): 60次")
    print("  - TPM (每分钟Token数): 300,000 tokens")
    print("  - 单次请求最大Token: 8,000 tokens (输入+输出)")
    print("  - 并发连接数: 建议 ≤ 10")
    
    print("\n💡 推荐配置:")
    print("  - 并发数(nproc): 3-5")
    print("  - 请求间隔(delay): 1.0-2.0秒")
    print("  - 图片压缩: 768px (已配置)")
    print("  - 超时时间: 120秒 (已配置)")
    
    print("\n⚠️  Token消耗估算:")
    print("  - 单张图片(768px): ~500-800 tokens")
    print("  - Prompt文本: ~200-500 tokens")
    print("  - 模型输出: ~500-1500 tokens")
    print("  - 单次评估预计: 1500-3000 tokens")
    print("  - 64个样本预计: 96,000-192,000 tokens")
    
    print("\n🚀 优化建议:")
    print("  1. 使用断点续评(--resume)避免重复调用")
    print("  2. 适当降低图片分辨率(已实现)")
    print("  3. 错误重试采用指数退避(已实现)")
    print("  4. 监控成功率，及时调整并发数")
    print("  5. 高峰期降低请求频率")
    
    print("\n📊 成本估算 (按DashScope定价):")
    print("  - Qwen-VL-Max: ¥0.012/1K tokens")
    print("  - 64样本评估: 约¥1.15-2.30")
    print("  - 含重试: 约¥1.50-3.00")
    
    print("=" * 70)


def analyze_errors(judge_csv: str):
    """分析评估中的错误"""
    df = pd.read_csv(judge_csv)
    
    print("\n" + "=" * 60)
    print("🔍 错误分析")
    print("=" * 60)
    
    # 检查空值
    empty_reas = df[df['judge_reas'].isna() | (df['judge_reas'] == '')]
    empty_cons = df[df['judge_cons'].isna() | (df['judge_cons'] == '')]
    empty_qua = df[df['judge_qua'].isna() | (df['judge_qua'] == '')]
    
    print(f"\n❌ 空值统计:")
    print(f"  judge_reas为空: {len(empty_reas)} 个")
    print(f"  judge_cons为空: {len(empty_cons)} 个")
    print(f"  judge_qua为空: {len(empty_qua)} 个")
    
    if len(empty_reas) > 0:
        print(f"\n  空值样本索引:")
        for idx in empty_reas['index'].head(10):
            print(f"    - {idx}")
    
    # 检查分数提取失败
    no_reasoning = df[df['Reasoning'].isna()]
    no_consistency = df[df['ApprConsistency'].isna()]
    
    print(f"\n⚠️  分数提取失败:")
    print(f"  Reasoning未提取: {len(no_reasoning)} 个")
    print(f"  ApprConsistency未提取: {len(no_consistency)} 个")
    
    # 检查低分样本
    low_score = df[df['score'] < 1.0]
    print(f"\n📉 低分样本 (score < 1.0):")
    print(f"  数量: {len(low_score)}")
    if len(low_score) > 0:
        print(f"  类别分布:")
        for cat, count in low_score['category'].value_counts().items():
            print(f"    - {cat}: {count}")
    
    print("=" * 60)


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        # 分析已有结果
        analyze_errors(sys.argv[1])
    else:
        # 显示API限制信息
        check_api_limits()
