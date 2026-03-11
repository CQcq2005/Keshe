#!/usr/bin/env python
"""
RISEBench 评估统一入口
使用通义千问评估豆包/质谱清言的图像编辑质量

使用示例:
    # 评估豆包
    python run.py --model doubao --nproc 3 --delay 1 --resume
    
    # 评估质谱清言
    python run.py --model zhipu --nproc 3 --delay 1 --resume
    
    # 评估自定义目录
    python run.py --output ./custom_output --input ./data --data ./data.json
"""

import os
import sys
import argparse
import os.path as osp
import pandas as pd

# 添加项目根目录到路径
sys.path.insert(0, osp.dirname(osp.abspath(__file__)))

from evaluate import run_evaluation
from eval.report import generate_html_report


# 预定义模型配置
MODEL_CONFIGS = {
    'doubao': {
        'name': '豆包',
        'output_dir': '豆包',
    },
    'zhipu': {
        'name': '质谱清言',
        'output_dir': '质谱清言',
    },
}

# 默认路径配置
DEFAULT_DATA_PATH = 'RISEBench-main/RISEBench-main/data/data_total.json'
DEFAULT_INPUT_DIR = 'RISEBench-main/RISEBench-main/data'


def main():
    parser = argparse.ArgumentParser(
        description='RISEBench 评估脚本 - 使用通义千问评估图像编辑质量',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python run.py --model doubao                  # 评估豆包
  python run.py --model zhipu --nproc 4         # 评估质谱清言，4并发
  python run.py --model doubao --no-resume      # 重新评估（不使用缓存）
  python run.py --output ./my_model --input ./data --data ./data.json  # 自定义路径
        '''
    )
    
    # 模型选择
    parser.add_argument(
        '--model', '-m',
        type=str,
        choices=['doubao', 'zhipu'],
        help='预定义模型: doubao(豆包) 或 zhipu(质谱清言)'
    )
    
    # 自定义路径（当不使用预定义模型时）
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='生成图片目录路径（包含 {category}_images/ 子目录）'
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        default=None,
        help='原始图片目录路径'
    )
    parser.add_argument(
        '--data', '-d',
        type=str,
        default=None,
        help='数据集JSON路径'
    )
    parser.add_argument(
        '--name', '-n',
        type=str,
        default=None,
        help='模型名称（用于输出文件命名）'
    )
    
    # 评估参数
    parser.add_argument(
        '--nproc',
        type=int,
        default=3,
        help='并发请求数 (默认: 3)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='请求间隔秒数 (默认: 1.0)'
    )
    parser.add_argument(
        '--resume',
        action='store_true',
        default=True,
        help='启用断点续评（默认启用）'
    )
    parser.add_argument(
        '--no-resume',
        action='store_false',
        dest='resume',
        help='禁用断点续评，重新评估所有样本'
    )
    
    # 输出控制
    parser.add_argument(
        '--no-html',
        action='store_true',
        help='不生成HTML报告'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细输出'
    )
    
    args = parser.parse_args()
    
    # 获取项目根目录
    project_root = osp.dirname(osp.abspath(__file__))
    
    # 确定路径配置
    if args.model:
        # 使用预定义模型配置
        config = MODEL_CONFIGS[args.model]
        model_name = config['name']
        output_dir = osp.join(project_root, config['output_dir'])
        input_dir = osp.join(project_root, DEFAULT_INPUT_DIR)
        data_path = osp.join(project_root, DEFAULT_DATA_PATH)
    else:
        # 使用自定义路径
        if not args.output:
            parser.error("必须指定 --model 或 --output")
        
        model_name = args.name or osp.basename(args.output)
        output_dir = args.output
        input_dir = args.input or osp.join(project_root, DEFAULT_INPUT_DIR)
        data_path = args.data or osp.join(project_root, DEFAULT_DATA_PATH)
    
    # 验证路径
    if not osp.exists(data_path):
        print(f"❌ 数据集文件不存在: {data_path}")
        sys.exit(1)
    
    if not osp.exists(output_dir):
        print(f"❌ 输出目录不存在: {output_dir}")
        sys.exit(1)
    
    if not osp.exists(input_dir):
        print(f"❌ 输入目录不存在: {input_dir}")
        sys.exit(1)
    
    # 打印配置
    print("=" * 60)
    print("🚀 RISEBench 评估任务")
    print("=" * 60)
    print(f"📦 模型名称: {model_name}")
    print(f"📂 输出目录: {output_dir}")
    print(f"📂 输入目录: {input_dir}")
    print(f"📂 数据集: {data_path}")
    print(f"⚙️  并发数: {args.nproc}")
    print(f"⚙️  请求间隔: {args.delay}秒")
    print(f"⚙️  断点续评: {'是' if args.resume else '否'}")
    print("=" * 60)
    
    # 运行评估
    print("\n📊 开始评估...\n")
    
    try:
        detail_df, summary_df = run_evaluation(
            data_path=data_path,
            output_dir=output_dir,
            input_dir=input_dir,
            model_name=model_name,
            nproc=args.nproc,
            delay=args.delay,
            resume=args.resume,
        )
        
        print("\n✅ 评估完成！")
        
        # 打印汇总结果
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
        
        # 生成HTML报告
        if not args.no_html:
            judge_csv = osp.join(output_dir, f"{model_name}_judge.csv")
            final_csv = osp.join(output_dir, f"{model_name}_final_evaluation.csv")
            html_path = osp.join(output_dir, f"{model_name}_report.html")
            
            generate_html_report(
                model_name=model_name,
                judge_csv=judge_csv,
                final_csv=final_csv,
                output_path=html_path
            )
            print(f"\n📄 HTML报告已生成: {html_path}")
        
        # 输出文件列表
        print("\n📁 输出文件:")
        print(f"   - {model_name}_judge.csv (详细评估结果)")
        print(f"   - {model_name}_final_evaluation.csv (汇总指标)")
        if not args.no_html:
            print(f"   - {model_name}_report.html (可视化报告)")
        print(f"   - {model_name}.pkl (断点续评缓存)")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 评估被用户中断")
        print("💡 提示: 已完成的结果已保存，下次运行将自动续评")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ 评估失败: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
