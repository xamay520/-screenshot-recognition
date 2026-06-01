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
        str: 识别后的对话内容，左一句右一句交错显示
    """
    ctx = new_context(method="screenshot_recognition_tool")
    client = LLMClient(ctx=ctx)

    # 构建多模态消息
    content_blocks = [{"type": "text", "text": "请识别这张对话截图，按照原图顺序左一句右一句输出对话内容。\n\n【重要格式要求】：\n- 像读聊天记录一样，左一句右一句交错显示\n- 每条消息单独一行，标注【左侧】或【右侧】\n- 按原图从上到下、从左到右的顺序输出\n- 示例格式：\n【左侧】你好\n【右侧】你好呀\n【左侧】今天吃什么？\n【右侧】火锅吧\n\n如果有多张图片（长截图），请按顺序识别并保持连贯。"}]

    # 添加所有图片
    for url in image_urls:
        content_blocks.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [
        SystemMessage(content="你是一个专业的对话截图识别专家，擅长从聊天截图中提取对话内容并区分不同角色的发言。\n\n识别规则：\n1. 观察消息气泡位置：通常左侧是发送者（可能带彩色气泡），右侧是接收者（白色/浅色气泡）\n2. 注意头像和昵称位置\n3. 识别时间戳和消息内容\n4. 如果是群聊，注意@消息和回复\n5. 保持对话的时序和逻辑连贯性\n\n输出格式【必须严格遵守】：\n- **必须**左一句右一句交错输出，不要先列所有左边的再列所有右边的\n- 每条消息单独一行\n- 明确标注【左侧】或【右侧】\n- 按原图从上到下、从左到右的顺序输出\n- 如果是多图长截图，按顺序处理并保持连贯\n- 表情包标注[表情]，图片标注[图片]，语音标注[语音消息]\n- 时间戳可以用()标注，如(10:30)"),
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
        str: 完整的对话记录，左一句右一句交错显示
    """
    ctx = new_context(method="batch_screenshot_recognition")
    client = LLMClient(ctx=ctx)

    # 构建多模态消息
    content_blocks = [{"type": "text", "text": "请按顺序识别这组对话截图（共{}张），这是一个长截图的各个部分。\n\n【重要格式要求】：\n- **必须**按照原图顺序左一句右一句输出\n- 像真实聊天记录一样交错显示双方对话\n- 每条消息单独一行，标注【左侧】或【右侧】\n- 示例格式：\n【左侧】消息1\n【右侧】消息2\n【左侧】消息3\n【右侧】消息4\n\n请整合所有对话，按原图顺序输出。"}]

    # 添加所有图片
    for i, url in enumerate(image_urls):
        content_blocks.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [
        SystemMessage(content="你是对话整理专家，擅长整合多个截图片段，形成完整、连贯的对话记录。\n\n整理规则【必须严格遵守】：\n1. **必须**按从上到下、从左到右的顺序读取所有截图\n2. **必须**左一句右一句交错输出，保持对话的自然流动\n3. 整合重复内容，去除截图表述\n4. 保持对话的时间顺序\n5. 明确标注每条消息的发送者位置【左侧】或【右侧】\n6. 注意消息之间的上下文关联\n7. 标注表情、图片、语音等特殊消息[表情][图片][语音消息]\n8. 时间戳可以用()标注，如(10:30)\n\n**禁止**：先列出所有【左侧】的消息，再列出所有【右侧】的消息！\n**必须**：像读聊天记录一样，一条左侧、一条右侧交错显示！"),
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
