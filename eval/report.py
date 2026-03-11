"""
RISEBench 报告生成模块
支持 JSON、Markdown、HTML 格式输出
"""

import json
import os
from datetime import datetime
import pandas as pd


class RISEBenchReport:
    """RISEBench 评估报告生成器"""
    
    def __init__(self, model_name: str = "Unknown"):
        self.model_name = model_name
        self.results = []
        self.summary = {}
        self.detail_data = None
    
    def load_from_csv(self, judge_csv: str, final_csv: str):
        """
        从评估结果CSV加载数据
        
        Args:
            judge_csv: 详细评估结果CSV路径
            final_csv: 汇总评估结果CSV路径
        """
        if os.path.exists(judge_csv):
            self.detail_data = pd.read_csv(judge_csv)
        
        if os.path.exists(final_csv):
            summary_df = pd.read_csv(final_csv)
            for _, row in summary_df.iterrows():
                metric = row['Metric']
                self.summary[metric] = {
                    'score': row['Score-Origin'],
                    'percent': row['Score-Percentage'],
                    'accuracy': row['Accuracy']
                }
    
    def add_record(self, case_id, instruction, scores, reasoning_text, plan_text=""):
        """添加单条评估记录"""
        record = {
            "id": case_id,
            "instruction": instruction,
            "scores": scores,
            "reasoning": reasoning_text,
            "plan": plan_text
        }
        self.results.append(record)
    
    def save_json(self, path: str = "report.json"):
        """保存为JSON格式"""
        data = {
            "model_name": self.model_name,
            "generated_at": datetime.now().isoformat(),
            "summary": self.summary,
            "results": self.results
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def save_markdown(self, path: str = "report.md"):
        """保存为Markdown格式"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# RISEBench 评估报告 - {self.model_name}\n\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 汇总部分
            if self.summary:
                f.write("## 评估汇总\n\n")
                f.write("| 指标 | 原始分 | 百分制 | 完成率 |\n")
                f.write("|------|--------|--------|--------|\n")
                for metric, values in self.summary.items():
                    score = f"{values['score']:.3f}" if values['score'] else "-"
                    percent = f"{values['percent']:.1f}%" if values['percent'] else "-"
                    accuracy = f"{values['accuracy']:.1%}" if values['accuracy'] else "-"
                    f.write(f"| {metric} | {score} | {percent} | {accuracy} |\n")
                f.write("\n")
            
            # 详细记录
            if self.results:
                f.write("## 详细结果\n\n")
                for r in self.results:
                    f.write(f"### Case {r['id']}\n\n")
                    f.write(f"**Instruction:** {r['instruction']}\n\n")
                    f.write("**Scores:**\n")
                    for k, v in r["scores"].items():
                        f.write(f"- {k}: {v}\n")
                    f.write("\n---\n\n")
    
    def save_html(self, path: str = "report.html"):
        """
        保存为HTML格式
        
        生成包含8个指标汇总、分类别统计、可视化图表的单页HTML报告
        """
        html_content = self._generate_html()
        with open(path, "w", encoding="utf-8") as f:
            f.write(html_content)
    
    def _generate_html(self) -> str:
        """生成HTML内容"""
        # 计算统计数据
        total_samples = len(self.detail_data) if self.detail_data is not None else 0
        
        # 获取各项指标
        overall = self.summary.get('Overall', {})
        temporal = self.summary.get('Temporal', {})
        causal = self.summary.get('Causal', {})
        spatial = self.summary.get('Spatial', {})
        logical = self.summary.get('Logical', {})
        reasoning = self.summary.get('Overall_Reasoning', {})
        consistency = self.summary.get('Overall_ApprConsistency', {})
        quality = self.summary.get('Overall_VisualPlausibility', {})
        
        # 分类别统计
        category_stats = {}
        if self.detail_data is not None:
            for cat in ['temporal_reasoning', 'causal_reasoning', 'spatial_reasoning', 'logical_reasoning']:
                cat_data = self.detail_data[self.detail_data['category'] == cat]
                if len(cat_data) > 0:
                    category_stats[cat] = {
                        'count': len(cat_data),
                        'avg_score': cat_data['score'].mean(),
                        'avg_reasoning': cat_data['Reasoning'].mean(),
                        'avg_consistency': cat_data['ApprConsistency'].mean(),
                        'avg_quality': cat_data['VisualPlausibility'].mean() if 'VisualPlausibility' in cat_data else None,
                    }
        
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RISEBench 评估报告 - {self.model_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ 
            text-align: center; 
            color: #2c3e50; 
            margin-bottom: 10px;
            font-size: 2em;
        }}
        .subtitle {{
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 30px;
        }}
        .card {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .card h2 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }}
        .metric-box {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .metric-box.secondary {{
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }}
        .metric-box.tertiary {{
            background: linear-gradient(135deg, #fc4a1a 0%, #f7b733 100%);
        }}
        .metric-value {{
            font-size: 2em;
            font-weight: bold;
        }}
        .metric-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        .metric-percent {{
            font-size: 0.85em;
            opacity: 0.8;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        th, td {{
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #3498db;
            color: white;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .score-bar {{
            height: 20px;
            background: #e0e0e0;
            border-radius: 10px;
            overflow: hidden;
        }}
        .score-fill {{
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            border-radius: 10px;
        }}
        .footer {{
            text-align: center;
            color: #7f8c8d;
            margin-top: 30px;
            padding: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 RISEBench 评估报告</h1>
        <p class="subtitle">模型: {self.model_name} | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 样本数: {total_samples}</p>
        
        <!-- 总体指标 -->
        <div class="card">
            <h2>🎯 总体评估指标</h2>
            <div class="metrics-grid">
                <div class="metric-box">
                    <div class="metric-value">{overall.get('score', 0):.2f}</div>
                    <div class="metric-label">Overall</div>
                    <div class="metric-percent">{overall.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box">
                    <div class="metric-value">{temporal.get('score', 0):.2f}</div>
                    <div class="metric-label">Temporal</div>
                    <div class="metric-percent">{temporal.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box">
                    <div class="metric-value">{causal.get('score', 0):.2f}</div>
                    <div class="metric-label">Causal</div>
                    <div class="metric-percent">{causal.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box">
                    <div class="metric-value">{spatial.get('score', 0):.2f}</div>
                    <div class="metric-label">Spatial</div>
                    <div class="metric-percent">{spatial.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box">
                    <div class="metric-value">{logical.get('score', 0):.2f}</div>
                    <div class="metric-label">Logical</div>
                    <div class="metric-percent">{logical.get('percent', 0):.1f}%</div>
                </div>
            </div>
        </div>
        
        <!-- 基础维度 -->
        <div class="card">
            <h2>📈 基础评估维度</h2>
            <div class="metrics-grid">
                <div class="metric-box secondary">
                    <div class="metric-value">{reasoning.get('score', 0):.2f}</div>
                    <div class="metric-label">Instruction Reasoning</div>
                    <div class="metric-percent">{reasoning.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box secondary">
                    <div class="metric-value">{consistency.get('score', 0):.2f}</div>
                    <div class="metric-label">Appearance Consistency</div>
                    <div class="metric-percent">{consistency.get('percent', 0):.1f}%</div>
                </div>
                <div class="metric-box secondary">
                    <div class="metric-value">{quality.get('score', 0):.2f}</div>
                    <div class="metric-label">Visual Plausibility</div>
                    <div class="metric-percent">{quality.get('percent', 0):.1f}%</div>
                </div>
            </div>
        </div>
        
        <!-- 分类别详情 -->
        <div class="card">
            <h2>📋 分类别统计</h2>
            <table>
                <tr>
                    <th>类别</th>
                    <th>样本数</th>
                    <th>平均分</th>
                    <th>Reasoning</th>
                    <th>Consistency</th>
                    <th>Quality</th>
                    <th>分数分布</th>
                </tr>'''
        
        # 添加各类别行
        category_names = {
            'temporal_reasoning': 'Temporal (时序推理)',
            'causal_reasoning': 'Causal (因果推理)',
            'spatial_reasoning': 'Spatial (空间推理)',
            'logical_reasoning': 'Logical (逻辑推理)',
        }
        
        for cat, name in category_names.items():
            stats = category_stats.get(cat, {})
            if stats:
                avg_score = stats.get('avg_score', 0) or 0
                bar_width = (avg_score / 5) * 100
                quality_val = f"{stats.get('avg_quality', 0):.2f}" if stats.get('avg_quality') else "N/A"
                html += f'''
                <tr>
                    <td>{name}</td>
                    <td>{stats.get('count', 0)}</td>
                    <td>{avg_score:.2f}</td>
                    <td>{stats.get('avg_reasoning', 0):.2f}</td>
                    <td>{stats.get('avg_consistency', 0):.2f}</td>
                    <td>{quality_val}</td>
                    <td>
                        <div class="score-bar">
                            <div class="score-fill" style="width: {bar_width}%"></div>
                        </div>
                    </td>
                </tr>'''
        
        html += '''
            </table>
        </div>
        
        <div class="footer">
            <p>RISEBench - Reasoning-based Image Synthesis Evaluation Benchmark</p>
            <p>Powered by 通义千问 (Qwen-VL-Max)</p>
        </div>
    </div>
</body>
</html>'''
        
        return html


# 保持向后兼容
class RIVEReport(RISEBenchReport):
    """向后兼容的别名"""
    pass


def generate_html_report(
    model_name: str,
    judge_csv: str,
    final_csv: str,
    output_path: str = None
) -> str:
    """
    便捷函数：生成HTML报告
    
    Args:
        model_name: 模型名称
        judge_csv: 详细评估结果CSV路径
        final_csv: 汇总评估结果CSV路径
        output_path: 输出HTML路径，默认为 {model_name}_report.html
    
    Returns:
        生成的HTML文件路径
    """
    report = RISEBenchReport(model_name)
    report.load_from_csv(judge_csv, final_csv)
    
    if output_path is None:
        output_path = f"{model_name}_report.html"
    
    report.save_html(output_path)
    return output_path
