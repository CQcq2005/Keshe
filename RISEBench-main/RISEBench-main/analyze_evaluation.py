import os
import json
import pandas as pd

# 汇总 gpt_eval 生成的真实结果
def main():
    model_name = 'sample_model'
    output_dir = f'outputs/{model_name}'
    judge_csv = f'{output_dir}/{model_name}_judge.csv'
    data_file = 'data/data_total.json'

    if not os.path.exists(judge_csv):
        print(f"错误: 找不到评估聚合文件 {judge_csv}")
        return

    # 读取聚合分数
    df = pd.read_csv(judge_csv)
    print("\nRISEBench 聚合结果（部分）：")
    print(df.head(10).to_string(index=False))

    # 读取原始样本，统计四大类完成率与百分比分
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data_df = pd.DataFrame(data)

    # 直接输出 Overall 与四类主任务百分比分
    overall_row = df[df['-'] == 'Overall']
    if not overall_row.empty:
        print(f"\n总体得分(百分比): {float(overall_row['Score-Percentage'].values[0]):.2f}%  完成率: {float(overall_row['Accuracy'].values[0]):.2f}")

    for cat in ['Temporal', 'Causal', 'Spatial', 'Logical']:
        row = df[df['-'] == cat]
        if not row.empty:
            print(f"{cat}  百分比: {float(row['Score-Percentage'].values[0]):.2f}%  完成率: {float(row['Accuracy'].values[0]):.2f}")

    # 保存一份简要摘要
    summary_csv = f'{output_dir}/{model_name}_evaluation_summary.csv'
    keep = df[df['-'].isin(['Overall','Temporal','Causal','Spatial','Logical'])]
    keep.to_csv(summary_csv, index=False)
    print(f"\n评估摘要已保存至: {summary_csv}")

if __name__ == "__main__":
    main()
