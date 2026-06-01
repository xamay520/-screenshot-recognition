"""
截图识别工具：识别对话截图并区分左右人物的对话内容
增强版：支持批量识别不同人物，添加识别时间
"""
import json
from typing import List
from datetime import datetime
from langchain.tools import tool
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import new_context
from langchain_core.messages import HumanMessage, SystemMessage


def get_current_timestamp():
    """获取当前时间戳"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@tool
def screenshot_recognition_tool(image_urls: List[str], group_name: str = "对话组") -> str:
    """
    识别对话截图并区分左右人物的对话内容。支持多张图片（长截图）。
    
    Args:
        image_urls: 对话截图的URL列表，支持多张图片（用于长截图分段识别）
        group_name: 对话组名称，用于区分不同人物的对话（如"张总-李总"、"客户-客服"等）
    
    Returns:
        str: 识别后的对话内容，左边在左边，右边在右边，末尾标注识别时间
    """
    ctx = new_context(method="screenshot_recognition_tool")
    client = LLMClient(ctx=ctx)
    start_time = get_current_timestamp()
    
    # 构建多模态消息
    content_blocks = [{"type": "text", "text": f"请识别这张对话截图，这是【{group_name}】的对话，输出时让【左边在左边，右边在右边】。\n\n【极其重要的格式要求】：\n输出时要视觉对齐，就像原始截图一样：\n\n左侧：消息内容\n                                    右侧：消息内容\n左侧：消息内容\n                                    右侧：消息内容\n\n【关键点】：\n1. \"左侧：\"要靠左\n2. \"右侧：\"要用空格缩进靠右\n3. 不要用【左侧】【右侧】这样的标签\n4. 直接写\"左侧：\"和\"右侧：\"\n\n如果有多张图片（长截图），请按顺序识别。"}]

    # 添加所有图片
    for url in image_urls:
        content_blocks.append({
            "type": "image_url",
            "image_url": {"url": url}
        })

    messages = [
        SystemMessage(content="你是一个专业的对话截图识别专家。\n\n【输出格式极其重要 - 必须严格遵守】\n\n**目标**：让输出的格式视觉上左边在左边，右边在右边，就像原始截图的对话布局。\n\n**正确格式**：\n左侧：消息内容1\n                                    右侧：消息内容2\n左侧：消息内容3\n                                    右侧：消息内容4\n\n**关键规则**：\n1. \"左侧：\"要靠左对齐（前面没有或很少空格）\n2. \"右侧：\"要用空格缩进靠右（模拟右侧位置）\n3. **不要**使用【左侧】【右侧】这样的标签！\n4. 直接写\"左侧：\"和\"右侧：\"\n5. 每条消息单独一行\n6. 按原图从上到下、从左到右的顺序输出\n7. 表情标注[表情]，图片标注[图片]，语音标注[语音消息]\n8. 时间戳用()标注，如(10:30)\n\n**正确示例**：\n左侧：你好\n                                    右侧：你好呀\n左侧：在吗？\n                                    右侧：在的\n左侧：下午开会吗？\n                                    右侧：开的，三点\n"),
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
            result = response.content
        elif isinstance(response.content, list):
            text_parts = []
            for item in response.content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            result = "\n".join(text_parts)
        else:
            result = str(response.content)
        
        end_time = get_current_timestamp()
        
        # 添加识别时间和说明
        footer = f"\n\n{'='*60}\n📋 识别信息\n{'='*60}\n📌 对话组：{group_name}\n⏰ 开始时间：{start_time}\n⏰ 识别完成：{end_time}\n📷 图片数量：{len(image_urls)}张\n💡 提示：本识别结果仅本次有效，图片数据未被保存"
        
        return result + footer

    except Exception as e:
        return f"识别失败: {str(e)}\n识别时间：{get_current_timestamp()}"


@tool
def batch_screenshot_recognition(image_groups: List[dict]) -> str:
    """
    批量识别多组不同人物的对话截图。
    
    Args:
        image_groups: 对话组列表，每组包含：
            - group_name: 对话组名称（如"张总-李总"、"客户-客服"）
            - image_urls: 该组的截图URL列表
    
    Returns:
        str: 所有对话组的识别结果，每组分别输出，末尾标注识别时间
    
    Example:
        image_groups=[
            {"group_name": "张总-李总", "image_urls": ["url1.png", "url2.png"]},
            {"group_name": "客户-客服", "image_urls": ["url3.png"]}
        ]
    """
    ctx = new_context(method="batch_screenshot_recognition")
    client = LLMClient(ctx=ctx)
    start_time = get_current_timestamp()
    
    if not image_groups:
        return "❌ 未提供任何对话组，请提供要识别的对话截图信息。"
    
    all_results = []
    total_groups = len(image_groups)
    
    for idx, group in enumerate(image_groups, 1):
        group_name = group.get("group_name", f"对话组{idx}")
        image_urls = group.get("image_urls", [])
        
        if not image_urls:
            all_results.append(f"\n{'='*60}\n📌 {group_name} (第{idx}/{total_groups}组)\n{'='*60}\n❌ 该组未提供截图URL")
            continue
        
        # 构建多模态消息
        content_blocks = [{"type": "text", "text": f"请识别这组对话截图，这是【{group_name}】的对话（第{idx}/{total_groups}组），输出时让【左边在左边，右边在右边】。\n\n【极其重要的格式要求】：\n输出时要视觉对齐，就像原始截图一样：\n\n左侧：消息内容\n                                    右侧：消息内容\n左侧：消息内容\n                                    右侧：消息内容\n\n关键点：\n1. \"左侧：\"要靠左\n2. \"右侧：\"要用空格缩进靠右\n3. 直接写\"左侧：\"和\"右侧：\"\n4. 每条消息单独一行\n5. 按原图顺序输出\n\n请识别这组对话（共{len(image_urls)}张图片）。"}]

        # 添加所有图片
        for url in image_urls:
            content_blocks.append({
                "type": "image_url",
                "image_url": {"url": url}
            })

        messages = [
            SystemMessage(content="你是一个专业的对话截图识别专家。\n\n【输出格式极其重要 - 必须严格遵守】\n\n**正确格式**：\n左侧：消息内容1\n                                    右侧：消息内容2\n左侧：消息内容3\n                                    右侧：消息内容4\n\n**必须遵守的规则**：\n1. \"左侧：\"靠左对齐\n2. \"右侧：\"用空格缩进靠右\n3. **禁止**使用【左侧】【右侧】这样的标签！\n4. 直接写\"左侧：\"和\"右侧：\"\n5. 每条消息单独一行\n6. 按原图顺序输出\n7. 表情标注[表情]，图片标注[图片]\n\n**正确示例**：\n左侧：你好\n                                    右侧：你好呀\n左侧：在吗？\n                                    右侧：在的\n"),
            HumanMessage(content=content_blocks)
        ]

        try:
            response = client.invoke(
                messages=messages,
                model="doubao-seed-2-0-pro-260215",
                temperature=0.7
            )

            if isinstance(response.content, str):
                result = response.content
            elif isinstance(response.content, list):
                text_parts = []
                for item in response.content:
                    if isinstance(item, str):
                        text_parts.append(item)
                    elif isinstance(item, dict) and item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                result = "\n".join(text_parts)
            else:
                result = str(response.content)

            all_results.append(f"\n{'='*60}\n📌 {group_name} (第{idx}/{total_groups}组)\n{'='*60}\n{result}")

        except Exception as e:
            all_results.append(f"\n{'='*60}\n📌 {group_name} (第{idx}/{total_groups}组)\n{'='*60}\n❌ 识别失败: {str(e)}")
    
    end_time = get_current_timestamp()
    
    # 汇总信息
    summary = f"\n\n{'='*60}\n📊 批量识别汇总\n{'='*60}\n⏰ 开始时间：{start_time}\n⏰ 完成时间：{end_time}\n📋 识别组数：{total_groups}组\n💡 提示：本识别结果仅本次有效，图片数据未被保存"
    
    return "\n".join(all_results) + summary
