import pandas as pd

df = pd.read_csv('豆包/豆包_judge.csv')

print('数据质量检查:')
print(f'总样本数: {len(df)}')
print(f'Reasoning非空: {df["Reasoning"].notna().sum()} ({df["Reasoning"].notna().sum()/len(df)*100:.1f}%)')
print(f'ApprConsistency非空: {df["ApprConsistency"].notna().sum()} ({df["ApprConsistency"].notna().sum()/len(df)*100:.1f}%)')
print(f'VisualPlausibility非空: {df["VisualPlausibility"].notna().sum()} ({df["VisualPlausibility"].notna().sum()/len(df)*100:.1f}%)')
print(f'score非空: {df["score"].notna().sum()} ({df["score"].notna().sum()/len(df)*100:.1f}%)')
print(f'\n按类别统计:')
print(df.groupby('category')[['Reasoning', 'ApprConsistency', 'VisualPlausibility', 'score']].count())
