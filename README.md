# RISEBench 图像编辑质量评估

基于 **RISEBench**（Reasoning-based Image Synthesis Evaluation Benchmark）论文的评估框架，使用**通义千问**多模态模型评估豆包和质谱清言的图像编辑质量。

---

## 📊 评估指标

本项目支持 **8个评估指标**：

### 类别综合分数（1-5分，可转换为百分制）
| 指标 | 说明 |
|------|------|
| **Temporal** | 时序推理任务的综合分数 |
| **Causal** | 因果推理任务的综合分数 |
| **Spatial** | 空间推理任务的综合分数 |
| **Logical** | 逻辑推理任务的综合分数 |
| **Overall** | 所有任务的平均综合分数 |

### 基础评估维度（1-5分）
| 指标 | 说明 |
|------|------|
| **Instruction Reasoning** | 推理对齐度：生成图像与指令描述的对齐程度 |
| **Appearance Consistency** | 外观一致性：非编辑区域与原图的一致性 |
| **Visual Plausibility** | 视觉质量：图像的真实感和生成质量 |

### 综合分数计算公式
```
Temporal/Causal/Spatial: 0.3×Consistency + 0.5×Reasoning + 0.2×Quality
Logical: 0.3×Consistency + 0.7×Reasoning
```

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

设置通义千问（DashScope）API密钥：

```bash
# Windows PowerShell
$env:DASHSCOPE_API_KEY = "your-api-key"

# Linux/Mac
export DASHSCOPE_API_KEY="your-api-key"
```

### 3. 运行评估

```bash
# 评估豆包
python run.py --model doubao

# 评估质谱清言
python run.py --model zhipu

# 自定义参数
python run.py --model doubao --nproc 4 --delay 1.5 --resume
```

---

## 📁 项目结构

```
├── run.py                  # 统一入口脚本
├── evaluate.py             # 核心评估逻辑
├── requirements.txt        # 项目依赖
├── README.md
│
├── configs/
│   ├── env.yaml            # 环境配置
│   └── dataset_rise.yaml   # 数据集配置
│
├── eval/
│   ├── report.py           # 报告生成（JSON/Markdown/HTML）
│   ├── scorer.py           # 评分器
│   └── visualize.py        # 可视化
│
├── utils/
│   ├── api_client.py       # 通义千问API客户端（含重试限流）
│   ├── image_utils.py      # 图像处理
│   ├── logging.py          # 日志
│   └── prompt_utils.py     # Prompt工具
│
├── RISEBench-main/.../data/  # 原始数据集
│   ├── data_total.json
│   ├── temporal_reasoning_images/
│   ├── causal_reasoning_images/
│   ├── spatial_reasoning_images/
│   └── logical_reasoning_images/
│
├── 豆包/                    # 豆包生成结果 + 评估输出
│   ├── temporal_reasoning_images/
│   ├── causal_reasoning_images/
│   ├── spatial_reasoning_images/
│   ├── logical_reasoning_images/
│   ├── 豆包_judge.csv
│   ├── 豆包_final_evaluation.csv
│   └── 豆包_report.html
│
└── 质谱清言/                # 质谱清言生成结果 + 评估输出
    ├── temporal_reasoning_images/
    ├── ...
    └── 质谱清言_report.html
```

---

## ⚙️ 命令行参数

```bash
python run.py [OPTIONS]

选项:
  --model, -m {doubao,zhipu}  预定义模型选择
  --output, -o PATH           自定义输出目录
  --input, -i PATH            自定义输入目录
  --data, -d PATH             自定义数据集路径
  --name, -n NAME             模型名称（用于文件命名）
  --nproc N                   并发请求数 (默认: 3)
  --delay N                   请求间隔秒数 (默认: 1.0)
  --resume                    启用断点续评 (默认启用)
  --no-resume                 禁用断点续评
  --no-html                   不生成HTML报告
  --verbose, -v               显示详细输出
```

---

## 📤 输出文件

评估完成后生成以下文件：

| 文件 | 说明 |
|------|------|
| `{模型名}_judge.csv` | 详细评估结果，包含每个样本的各维度分数 |
| `{模型名}_final_evaluation.csv` | 汇总指标，8个评估指标的统计 |
| `{模型名}_report.html` | 可视化HTML报告 |
| `{模型名}.pkl` | 断点续评缓存文件 |

---

## 🔄 断点续评

项目支持断点续评功能：
- 评估过程中的结果会实时保存到 `.pkl` 缓存文件
- 如果评估中断，下次运行会自动跳过已完成的样本
- 使用 `--no-resume` 可强制重新评估所有样本

---

## 🛡️ 重试与限流

API客户端内置增强重试机制：
- **指数退避**：初始延迟2秒，每次翻倍，最大60秒
- **限流处理**：429错误时自动延长等待时间（10秒+）
- **请求间隔**：通过 `--delay` 控制，防止触发API限流
- **自动重试**：最多5次重试，处理网络错误和服务器临时故障

---

## 📚 参考

- [RISEBench 论文](https://arxiv.org/abs/xxx)
- [通义千问 API 文档](https://help.aliyun.com/document_detail/xxx.html)
