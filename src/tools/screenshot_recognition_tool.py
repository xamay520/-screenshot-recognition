"""
截图识别工具：识别对话截图并区分左右人物的对话内容
"""
import json
from typing import List
from langchain.tools import tool
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import new_context
from langchain_core.messages import HumanMessage, SystemMessage


@tool
def screenshot_recognition_tool(image_urls: List[str]) -> str:
    """
    识别对话截图并区分左右人物的对话内容。支持多张图片（长截图）。

    Args:
        image_urls: 对话截图的URL列表，支持多张图片（用于长截图分段识别）

    Returns:
        str: 识别后的对话内容，左边在左边，右边在右边
    """
    ctx = new_context(method="screenshot_recognition_tool")
    client = LLMClient(ctx=ctx)

    # 构建多模态消息
    content_blocks = [{"type": "text", "text": "请识别这张对话截图，输出时让【左边在左边，右边在右边】。\n\n【极其重要的格式要求】：\n输出时要视觉对齐，就像原始截图一样：\n\n左侧：消息内容\n                                    右侧：消息内容\n左侧：消息内容\n                                    右侧：消息内容\n\n【关键点】：\n1. \"左侧：\"要靠左\n2. \"右侧：\"要用空格缩进靠右\n3. 不要用【左侧】【右侧】这样的标签\n4. 直接写\"左侧：\"和\"右侧：\"\n\n示例：\n左侧：你好\n                                    右侧：你好呀\n左侧：今天吃什么？\n                                    右侧：火锅吧\n\n如果有多张图片（长截图），请按顺序识别。"}]

    # 添加所有图片
    for url in image_urls:
        content_blocks.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [
        SystemMessage(content="你是一个专业的对话截图识别专家。\n\n【输出格式极其重要 - 必须严格遵守】\n\n**目标**：让输出的格式视觉上左边在左边，右边在右边，就像原始截图的对话布局。\n\n**正确格式**：\n左侧：消息内容1\n                                    右侧：消息内容2\n左侧：消息内容3\n                                    右侧：消息内容4\n\n**关键规则**：\n1. \"左侧：\"要靠左对齐（前面没有或很少空格）\n2. \"右侧：\"要用空格缩进靠右（模拟右侧位置）\n3. **不要**使用【左侧】【右侧】这样的标签！\n4. 直接写\"左侧：\"和\"右侧：\"\n5. 每条消息单独一行\n6. 按原图从上到下、从左到右的顺序输出\n7. 表情标注[表情]，图片标注[图片]，语音标注[语音消息]\n8. 时间戳用()标注，如(10:30)\n\n**错误示例（绝对不要这样输出）**：\n【左侧】你好\n【右侧】你好呀\n左侧：你好\n右侧：你好呀\n\n**正确示例**：\n左侧：你好\n                                    右侧：你好呀\n左侧：在吗？\n                                    右侧：在的\n左侧：下午开会吗？\n                                    右侧：开的，三点\n"),
        HumanMessage(content=content_blocks)
    ]

    try:
        response = client.invoke(
            messages=messages,
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7
        )

        # 处理响应内容
        if isinstance(response.content, str):
            return response.content
        elif isinstance(response.content, list):
            # 如果是列表，提取所有文本内容
            text_parts = []
            for item in response.content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            return "\n".join(text_parts)
        else:
            return str(response.content)

    except Exception as e:
        return f"识别失败: {str(e)}"


@tool
def batch_screenshot_recognition(image_urls: List[str]) -> str:
    """
    批量识别多张对话截图，适合长截图分段落识别后统一处理。

    Args:
        image_urls: 对话截图URL列表（每张图代表截图的一个部分）

    Returns:
        str: 完整的对话记录，左边在左边，右边在右边
    """
    ctx = new_context(method="batch_screenshot_recognition")
    client = LLMClient(ctx=ctx)

    # 构建多模态消息
    content_blocks = [{"type": "text", "text": "请按顺序识别这组对话截图（共{}张）。\n\n【极其重要的格式要求】：\n输出时要让【左边在左边，右边在右边】视觉对齐：\n\n左侧：消息内容\n                                    右侧：消息内容\n左侧：消息内容\n                                    右侧：消息内容\n\n关键点：\n1. \"左侧：\"靠左\n2. \"右侧：\"用空格缩进靠右\n3. 不要用【左侧】【右侧】标签\n4. 直接写\"左侧：\"和\"右侧：\"\n\n请整合所有对话，按原图顺序输出。"}]

    # 添加所有图片
    for i, url in enumerate(image_urls):
        content_blocks.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [
        SystemMessage(content="你是对话整理专家，擅长整合多个截图片段。\n\n【输出格式极其重要 - 必须严格遵守】\n\n**目标**：让输出的格式视觉上左边在左边，右边在右边。\n\n**正确格式（关键）**：\n左侧：消息内容1\n                                    右侧：消息内容2\n左侧：消息内容3\n                                    右侧：消息内容4\n\n**必须遵守的规则**：\n1. \"左侧：\"靠左对齐\n2. \"右侧：\"用空格缩进靠右（模拟右侧位置，大约35个空格）\n3. **禁止**使用【左侧】【右侧】这样的标签！\n4. 直接写\"左侧：\"和\"右侧：\"\n5. 每条消息单独一行\n6. 按原图顺序输出\n7. 表情标注[表情]，图片标注[图片]，语音标注[语音消息]\n8. 时间戳用()标注\n\n**错误格式（绝对不要这样）**：\n【左侧】你好\n【右侧】你好呀\n\n**正确格式（必须这样）**：\n左侧：你好\n                                    右侧：你好呀\n"),
        HumanMessage(content=content_blocks)
    ]

    try:
        response = client.invoke(
            messages=messages,
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7
        )

        if isinstance(response.content, str):
            return response.content
        elif isinstance(response.content, list):
            text_parts = []
            for item in response.content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            return "\n".join(text_parts)
        else:
            return str(response.content)

    except Exception as e:
        return f"批量识别失败: {str(e)}"
