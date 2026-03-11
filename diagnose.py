"""
诊断评估问题：检查API调用、图片路径、分数提取等
"""
import pandas as pd
import os
import json
from pathlib import Path

def diagnose_data():
    """诊断数据和结果"""
    
    print("=" * 70)
    print("🔍 诊断报告")
    print("=" * 70)
    
    # 1. 检查数据集
    data_path = "RISEBench-main/RISEBench-main/data/data_total.json"
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"\n📊 数据集信息:")
    print(f"   总样本数: {len(data)}")
    
    categories = {}
    for item in data:
        cat = item['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    for cat, count in categories.items():
        print(f"   - {cat}: {count}")
    
    # 2. 检查豆包结果
    print(f"\n📁 豆包模型结果:")
    judge_csv = "豆包/豆包_judge.csv"
    if os.path.exists(judge_csv):
        df = pd.read_csv(judge_csv)
        print(f"   评估样本数: {len(df)}")
        print(f"   Reasoning非空: {df['Reasoning'].notna().sum()}/{len(df)} ({df['Reasoning'].notna().sum()/len(df)*100:.1f}%)")
        print(f"   ApprConsistency非空: {df['ApprConsistency'].notna().sum()}/{len(df)} ({df['ApprConsistency'].notna().sum()/len(df)*100:.1f}%)")
        print(f"   VisualPlausibility非空: {df['VisualPlausibility'].notna().sum()}/{len(df)} ({df['VisualPlausibility'].notna().sum()/len(df)*100:.1f}%)")
        
        print(f"\n   按类别统计得分:")
        for cat in ['temporal_reasoning', 'causal_reasoning', 'spatial_reasoning', 'logical_reasoning']:
            cat_df = df[df['category'] == cat]
            if len(cat_df) > 0:
                print(f"   - {cat}:")
                print(f"     数量: {len(cat_df)}")
                print(f"     Reasoning均值: {cat_df['Reasoning'].mean():.2f}")
                print(f"     ApprConsistency均值: {cat_df['ApprConsistency'].mean():.2f}")
                print(f"     score均值: {cat_df['score'].mean():.2f}")
                print(f"     complete率: {cat_df['complete'].mean():.2f}")
    
    # 3. 检查图片路径
    print(f"\n🖼️  图片路径检查:")
    for model in ['豆包', '质谱清言']:
        if os.path.exists(model):
            print(f"   {model}:")
            for cat in ['temporal_reasoning', 'causal_reasoning', 'spatial_reasoning', 'logical_reasoning']:
                img_dir = f"{model}/{cat}_images"
                if os.path.exists(img_dir):
                    images = [f for f in os.listdir(img_dir) if f.endswith(('.png', '.jpg', '.jpeg', '.webp'))]
                    print(f"     - {cat}_images: {len(images)} 张图片")
                else:
                    print(f"     - {cat}_images: ❌ 目录不存在")
    
    # 4. 检查API响应示例
    print(f"\n🤖 API响应示例 (logical类别):")
    if os.path.exists(judge_csv):
        df = pd.read_csv(judge_csv)
        logical = df[df['category'] == 'logical_reasoning'].iloc[0]
        print(f"   样本: {logical['index']}")
        print(f"   instruction: {logical['instruction'][:80]}...")
        print(f"   Reasoning: {logical['Reasoning']}")
        print(f"   ApprConsistency: {logical['ApprConsistency']}")
        print(f"   judge_reas末尾300字符:")
        if pd.notna(logical['judge_reas']):
            print(f"   {logical['judge_reas'][-300:]}")
        else:
            print(f"   ❌ 空值")
    
    # 5. 分析负分问题
    print(f"\n⚠️  负分问题分析:")
    if os.path.exists(judge_csv):
        df = pd.read_csv(judge_csv)
        low_score = df[df['score'] < 1]
        if len(low_score) > 0:
            print(f"   得分 < 1 的样本数: {len(low_score)}")
            print(f"   类别分布:")
            for cat, count in low_score['category'].value_counts().items():
                print(f"     - {cat}: {count}")
            
            print(f"\n   低分样本示例:")
            for i in range(min(3, len(low_score))):
                row = low_score.iloc[i]
                print(f"     [{row['index']}] Reasoning={row['Reasoning']}, Consistency={row['ApprConsistency']}, score={row['score']}")
    
    # 6. 提出建议
    print(f"\n💡 诊断建议:")
    if os.path.exists(judge_csv):
        df = pd.read_csv(judge_csv)
        logical = df[df['category'] == 'logical_reasoning']
        
        # 检查logical类别的得分
        if logical['score'].mean() < 1:
            print(f"   ⚠️ logical类别平均分过低 ({logical['score'].mean():.2f})")
            print(f"      原因可能是:")
            print(f"      1. 模型生成的图片质量较差")
            print(f"      2. prompt设计不合理")
            print(f"      3. 评判标准过于严格")
            print(f"      建议: 检查logical类别的prompt和生成图片")
        
        # 检查是否有API调用失败
        empty_judge = df[df['judge_reas'].isna() | (df['judge_reas'] == '')]
        if len(empty_judge) > 0:
            print(f"   ⚠️ 有{len(empty_judge)}个样本的judge_reas为空")
            print(f"      可能原因: API调用失败或超时")
        
        # 检查VisualPlausibility
        if df['VisualPlausibility'].isna().sum() > 16:
            print(f"   ⚠️ VisualPlausibility有{df['VisualPlausibility'].isna().sum()}个空值")
            print(f"      (logical类别不评估质量，16个空值是正常的)")
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    diagnose_data()
