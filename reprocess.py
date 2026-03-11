"""
重新处理已有的judge.csv文件，提取分数并生成汇总报告
"""
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from evaluate import extract_score, calculate_score, calculate_completion, compute_summary
from eval.report import generate_html_report

def reprocess_results(judge_csv: str):
    """重新处理评估结果"""
    print(f"📂 加载数据: {judge_csv}")
    data = pd.read_csv(judge_csv)
    
    # 重新提取分数
    print("🔄 重新提取分数...")
    judges = []
    for i in range(len(data)):
        judges.append({
            'judge1': data.iloc[i]['judge_cons'],
            'judge2': data.iloc[i]['judge_reas'],
            'judge3': data.iloc[i]['judge_qua']
        })
    
    reasoning_scores = []
    consistency_scores = []
    quality_scores = []
    
    for judge in judges:
        # 提取一致性分数
        score1 = extract_score(judge.get('judge1', ''))
        # 提取推理分数
        score2 = extract_score(judge.get('judge2', ''))
        # 提取质量分数
        score3 = extract_score(judge.get('judge3', ''))
        
        # 处理一致性分数
        if score1:
            consistency_scores.append(score1[0])
        else:
            consistency_scores.append(None)
        
        # 处理推理分数
        if score2:
            # logical类别返回0/1，转换为1-5
            if len(score2) == 1 and score2[0] <= 1:
                reasoning_scores.append(4 * score2[0] + 1)
            else:
                reasoning_scores.append(score2[0])
        else:
            reasoning_scores.append(None)
        
        # 处理质量分数
        if score3:
            quality_scores.append(score3[0])
        else:
            quality_scores.append(None)
    
    # 更新分数列
    data['Reasoning'] = reasoning_scores
    data['ApprConsistency'] = consistency_scores
    data['VisualPlausibility'] = quality_scores
    
    # 重新计算综合分数
    data['score'] = data.apply(calculate_score, axis=1)
    data['complete'] = data.apply(calculate_completion, axis=1)
    
    # 保存更新的详细结果
    data.to_csv(judge_csv, index=False, encoding='utf-8')
    print(f"💾 更新详细结果: {judge_csv}")
    
    # 计算汇总指标
    summary = compute_summary(data)
    summary_df = pd.DataFrame(summary, index=["Score-Origin", "Score-Percentage", "Accuracy"]).T
    summary_df.reset_index(inplace=True)
    summary_df.columns = ["Metric", "Score-Origin", "Score-Percentage", "Accuracy"]
    
    # 保存汇总结果
    output_dir = os.path.dirname(judge_csv)
    model_name = os.path.basename(output_dir)
    final_csv = os.path.join(output_dir, f"{model_name}_final_evaluation.csv")
    summary_df.to_csv(final_csv, index=False)
    print(f"💾 更新汇总结果: {final_csv}")
    
    # 生成HTML报告
    html_path = os.path.join(output_dir, f"{model_name}_report.html")
    generate_html_report(model_name, judge_csv, final_csv, html_path)
    print(f"📄 更新HTML报告: {html_path}")
    
    # 打印汇总
    print("\n" + "=" * 60)
    print("📊 评估结果汇总")
    print("=" * 60)
    
    # 格式化输出，处理NaN和-1
    for _, row in summary_df.iterrows():
        metric = row['Metric']
        origin = row['Score-Origin']
        percent = row['Score-Percentage']
        accuracy = row['Accuracy']
        
        # 格式化Origin
        origin_str = f"{origin:.4f}" if pd.notna(origin) else "N/A"
        
        # 格式化Percentage
        if pd.notna(percent):
            percent_str = f"{percent:.2f}%"
        else:
            percent_str = "N/A"
        
        # 格式化Accuracy（-1表示不适用）
        if accuracy == -1:
            accuracy_str = "N/A"
        elif pd.notna(accuracy):
            accuracy_str = f"{accuracy:.4f}"
        else:
            accuracy_str = "N/A"
        
        print(f"{metric:25s} | {origin_str:>8s} | {percent_str:>10s} | {accuracy_str:>8s}")
    
    print("=" * 60)
    print("说明:")
    print("  - Score-Origin: 原始分数(1-5分制)")
    print("  - Score-Percentage: 百分制分数(0-100%)")
    print("  - Accuracy: 完美匹配率(仅适用于类别汇总)")
    print("  - N/A: 不适用该指标")
    print("=" * 60)
    
    return data, summary_df

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("用法: python reprocess.py <judge_csv路径>")
        print("示例: python reprocess.py 豆包/豆包_judge.csv")
        sys.exit(1)
    
    reprocess_results(sys.argv[1])
