import json
import openai
from PIL import Image
import base64


class RIVEvaluator:
    """
    RIVE 评估器：
    使用 LLM 自动对编辑结果进行评分，包括：
    - 推理逻辑正确性 (Reasoning Accuracy)
    - 编辑执行一致性 (Execution Consistency)
    - 视觉保真度 (Visual Fidelity)
    """

    def __init__(self, model_name="gpt-4o-mini"):
        self.model_name = model_name

    def encode_image(self, image):
        with open(image, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def score(self, original_image, edited_image, instruction, reasoning_output):
        """
        输入：原图、编辑图、编辑指令、推理文本
        输出：一个 dict 包含评分项
        """

        img_original = self.encode_image(original_image)
        img_edited = self.encode_image(edited_image)

        prompt = f"""
你是一个图像编辑评估专家。

任务：根据“编辑指令”和“推理计划”，判断模型产生的编辑结果是否正确。

请根据以下标准评分（0-10分）：

1. Reasoning Correctness：
   - 推理是否逻辑合理？
   - 是否理解指令和图像内容？

2. Editing Execution：
   - 编辑计划是否被忠实执行？
   - 编辑是否符合编辑指令？

3. Visual Quality：
   - 图像是否自然？
   - 是否有 artifact / 崩图？

请用 JSON 格式输出，示例：
{{
  "reasoning_score": 8.5,
  "execution_score": 9.0,
  "visual_score": 7.5,
  "comments": "编辑执行优秀，但视觉质量一般。"
}}

原图（base64）:
{img_original}

编辑图（base64）:
{img_edited}

编辑指令:
{instruction}

推理输出:
{reasoning_output}
"""

        response = openai.ChatCompletion.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response["choices"][0]["message"]["content"]
        try:
            return json.loads(text)
        except:
            return {"raw_response": text}
