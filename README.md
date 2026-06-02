# 截图对话识别助手

🎯 **智能识别对话截图，左边在左边，右边在右边**

## 功能特性

✅ **智能识别** - 自动识别各种聊天软件的截图（微信、QQ、钉钉等）
✅ **视觉对齐** - 输出格式左边在左边，右边在右边
✅ **批量处理** - 支持多组不同人物的对话批量识别
✅ **长截图支持** - 多张图片分段识别并整合
✅ **上下文记忆** - 支持多轮对话交互

## 使用方法

### 1. 配置代理（如需要）

如果你的网络需要代理才能访问外部图片，先运行：

```bash
source scripts/setup_proxy.sh
```

### 2. 使用截图识别

直接发送截图给Agent，它会自动识别并输出：

```
左侧：你好
                                    右侧：你好呀
左侧：在吗？
                                    右侧：在的
```

### 3. 批量识别不同人物

```python
from tools.screenshot_recognition_tool import batch_screenshot_recognition

image_groups = [
    {"group_name": "张总-李总", "image_urls": ["url1.png"]},
    {"group_name": "客户-客服", "image_urls": ["url2.png", "url3.png"]}
]

result = batch_screenshot_recognition.invoke({"image_groups": image_groups})
```

## 项目结构

```
.
├── config/                      # 配置文件
│   └── agent_llm_config.json    # 模型配置
├── scripts/                     # 脚本工具
│   └── setup_proxy.sh          # 代理配置
├── src/                         # 源代码
│   ├── agents/                 # Agent核心
│   │   └── agent.py
│   └── tools/                  # 工具函数
│       └── screenshot_recognition_tool.py
├── tests/                       # 测试文件
├── README.md                    # 说明文档
├── PRIVACY.md                   # 隐私说明
└── AGENT.md                     # Agent规范
```

## 技术栈

- **框架**: LangChain + LangGraph
- **模型**: doubao-seed-2-0-pro-260215 (多模态大模型)
- **记忆**: 滑动窗口记忆机制
- **语言**: Python 3.10+

## 数据隐私

🔒 **重要承诺**：
- 图片数据**不被保存**
- 仅用于本次识别
- 识别完成后立即销毁
- 不用于模型训练

详见 [PRIVACY.md](PRIVACY.md)

## 部署发布

### 发布到 Coze 平台

1. 打开 [https://www.coze.cn](https://www.coze.cn)
2. 创建新 Bot
3. 复制 `config/agent_llm_config.json` 中的 `sp` 字段作为 System Prompt
4. 选择多模态模型
5. 发布到豆包/扣子

### GitHub 部署

```bash
# 克隆仓库
git clone https://github.com/你的用户名/screenshot-recognition.git

# 进入目录
cd screenshot-recognition

# 安装依赖
uv sync

# 运行
uv run python src/main.py
```

## 环境变量

| 变量名 | 说明 | 必填 |
|--------|------|------|
| `COZE_WORKLOAD_IDENTITY_API_KEY` | API密钥 | ✅ |
| `COZE_INTEGRATION_MODEL_BASE_URL` | 模型API地址 | ✅ |
| `HTTP_PROXY` / `HTTPS_PROXY` | 代理地址（可选） | 如果网络受限 |

## License

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
