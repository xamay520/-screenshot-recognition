# 截图识别工具使用说明

## 功能概述

这是一个专门用于识别对话截图的 Agent 工具，能够：
- ✅ 识别各种聊天软件的截图（微信、QQ、钉钉、企业微信等）
- ✅ 准确区分左右两侧人物的对话内容
- ✅ 支持长截图（多张图片分段识别）
- ✅ 保持对话的时序和逻辑连贯性

## 工具列表

### 1. screenshot_recognition_tool（单图识别）
用于识别单张对话截图

**输入参数：**
- `image_urls`: 对话截图的URL列表（可以是单张或多张）

**使用示例：**
```
请识别这张对话截图，区分左右人物的对话：
https://your-image-url.com/chat.png
```

### 2. batch_screenshot_recognition（批量识别）
适合长截图分段落识别后统一处理

**输入参数：**
- `image_urls`: 多张对话截图URL列表（按顺序代表长截图的各个部分）

**使用示例：**
```
这是一个长截图的3个部分，请按顺序识别并整理：
https://your-image-url.com/part1.png
https://your-image-url.com/part2.png
https://your-image-url.com/part3.png
```

## 输出格式示例

识别结果会按照以下格式输出：

```
**左侧人物（A）：**
- 消息内容1
- 消息内容2

**右侧人物（B）：**
- 消息内容1
- 消息内容2

[如果有多轮对话，继续按顺序列出...]
```

## 使用场景

### 场景1：普通对话截图识别
用户上传一张普通的聊天截图，Agent 自动识别并区分对话双方

### 场景2：长截图识别
用户上传多张长截图的分段图片，Agent 整合所有对话并按时间顺序整理

### 场景3：群聊截图识别
识别群聊中的对话，注意@消息和回复的上下文关系

## 注意事项

1. **图片URL要求**：
   - 图片URL必须是可以公开访问的
   - 支持 PNG、JPG、JPEG 等常见图片格式
   - 图片清晰度越高识别越准确

2. **长截图处理**：
   - 建议将长截图分成 3-5 张图片上传
   - 确保相邻图片有少量重叠以便衔接
   - 使用 batch_screenshot_recognition 工具进行批量识别

3. **识别准确性**：
   - 对于模糊、截图不完整的情况，可能影响识别效果
   - 表情包、图片、语音消息会标注为 [表情]、[图片]、[语音]
   - 时间戳信息也会被提取

4. **对话理解**：
   - Agent 会根据气泡位置、头像、昵称等判断发言者
   - 保持对话的时间顺序和逻辑连贯性
   - 对于不确定的内容会给出合理推测

## 集成使用

如果你想在代码中直接调用这个工具：

```python
from tools.screenshot_recognition_tool import screenshot_recognition_tool

# 单图识别
result = screenshot_recognition_tool.invoke({
    "image_urls": ["https://example.com/chat.png"]
})

# 批量识别（长截图）
result = batch_screenshot_recognition.invoke({
    "image_urls": [
        "https://example.com/part1.png",
        "https://example.com/part2.png",
        "https://example.com/part3.png"
    ]
})
```

## 限制与局限性

- ❌ 无法识别被裁剪、遮挡或不完整的截图
- ❌ 无法识别严重模糊或分辨率过低的图片
- ❌ 对于特殊字体或emoji表情可能识别不准确
- ❌ 无法理解语音消息的具体内容（会标注为[语音]）

## 优化建议

为了获得最佳识别效果：
1. 使用清晰度高的截图
2. 确保截图完整，不要裁剪重要内容
3. 长截图尽量分成多个部分上传
4. 避免截图中有大面积的水印或遮挡物
