import textwrap
import base64

def build_reasoning_prompt(instruction: str, image_base64: str = None) -> str:
    """
    构造给 LLM 的推理 prompt。
    image_base64 可选，如果提供，会以 base64 形式拼入提示中（部分 LLM 支持）。
    """
    prompt = textwrap.dedent(f"""
    你是一个视觉推理与编辑规划专家。任务：给出对输入图片的理解（Reasoning），并输出可执行的编辑计划（Editing Plan）。
    输出格式必须包含两个明确段落：[Reasoning] 和 [Editing Plan]。

    示例输出格式：
    [Reasoning]
    1. 识别左侧人物为成年男性...
    2. 背景为室内灯光...
    [Editing Plan]
    Step 1: 区分前景/背景，抠出左侧人物。
    Step 2: 将衣服改为黑色（保留原始纹理）。
    Step 3: 将背景替换为城市夜景，保留光照方向。

    请基于下面的信息生成 Reasoning 与 Editing Plan，并尽量精简且步骤明确。
    编辑指令：
    {instruction}
    """).strip()

    if image_base64:
        prompt += "\n\n注意：图片已以 base64 格式附在后面（仅供参考）。\n\nImage (base64):\n" + image_base64

    return prompt


def plan_to_prompt(plan_text: str) -> str:
    """
    将解析出的编辑计划（plan_text）转换成给图像编辑模型的 prompt（自然语言）。
    如果 plan_text 已经是自然语言，直接返回；也可以在这里做微调或模板化。
    """
    header = "根据以下编辑计划执行图像编辑（请严格按照步骤，不要引入额外改变）：\n\n"
    return header + plan_text.strip()
