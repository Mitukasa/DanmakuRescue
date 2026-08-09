# DanmakuRescue - 直播弹幕 AI 助手

直播时遇到不会回答的弹幕？DanmakuRescue 帮你实时生成回复！

## 功能演示

![功能演示](screenshot.png)

如上图所示：
- **左侧**：实时弹幕列表，显示观众发送的弹幕
- **中间**：AI 智能回复，根据弹幕内容自动生成回复
- **右侧**：弹幕详细信息，包括来源平台、用户名等

**工作流程**：
1. 系统实时获取直播间弹幕
2. 主播勾选需要回答的弹幕
3. AI 分析弹幕意图，从知识库或联网搜索获取信息
4. 生成自然、简短的回复显示在悬浮窗中
5. 主播参考回复，用自己的语言回答观众

## 功能特性

- **实时弹幕获取** - 支持 B站、抖音、视频号等多平台
- **智能意图识别** - 自动区分产品问题、通用问题、闲聊
- **知识库检索** - 上传产品资料，RAG 智能检索
- **联网搜索** - 知识库没有的内容自动联网搜索
- **AI 回复生成** - 基于 DeepSeek 等大模型生成自然回复
- **悬浮窗显示** - 透明悬浮窗，不影响直播画面
- **多风格支持** - 自然、专业、幽默等多种回复风格

## 快速开始

### 1. 安装依赖

**后端：**
```bash
cd backend
pip install -r requirements.txt
```

**前端：**
```bash
cd frontend
npm install
```

### 2. 配置

复制配置模板并填写你的 API Key：

```bash
cp config/settings.yaml.example config/settings.yaml
```

编辑 `config/settings.yaml`：

```yaml
llm:
  provider: deepseek        # 支持 deepseek / openai / qwen
  api_key: "your-api-key"   # 填写你的 API Key
  model: deepseek-chat      # 推荐 deepseek-chat
```

### 3. 启动

**启动后端：**
```bash
cd backend
python run.py
```

**启动前端（新窗口）：**
```bash
cd frontend
npm run dev
```

**启动悬浮窗（新窗口）：**
```bash
cd frontend
npm run electron:dev
```

### 4. 使用

1. 打开 Web 后台：http://127.0.0.1:3000
2. 配置直播间：系统配置 → 平台配置 → 填写房间号
3. 上传知识库（可选）：知识库管理 → 上传产品资料
4. 在悬浮窗中查看弹幕，勾选需要回答的弹幕
5. 点击「生成回复」，AI 自动生成回复

## 配置说明

### LLM 配置

```yaml
llm:
  provider: deepseek        # 模型提供商
  api_key: ""               # API Key
  model: deepseek-chat      # 模型名称
  base_url: ""              # API 地址（可选）
  temperature: 0.3          # 温度（0-1）
  max_tokens: 100           # 最大 token 数
```

支持的提供商：
- `deepseek` - DeepSeek API
- `openai` - OpenAI API
- `qwen` - 通义千问 API

### 平台配置

```yaml
platforms:
  bilibili:
    enabled: true
    room_id: "12345"        # B站直播间号
  douyin:
    enabled: false
    room_id: ""             # 抖音直播间 ID
  wechat:
    enabled: false
    room_id: ""             # 视频号直播间 ID
```

### 回复风格

```yaml
reply:
  max_length: 50            # 最大字数
  style: "口语化"           # 风格：自然/专业/幽默/口语化
  custom_prompt: ""         # 自定义提示词（可选）
```

## 项目结构

```
DanmakuRescue/
├── backend/              # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py       # FastAPI 入口
│   │   ├── config.py     # 配置管理
│   │   ├── models/       # 数据模型
│   │   ├── services/     # 业务服务
│   │   │   ├── llm_service.py        # LLM 调用
│   │   │   ├── intent_service.py     # 意图识别
│   │   │   ├── rag_service.py        # RAG 检索
│   │   │   ├── danmaku_service.py    # 弹幕获取
│   │   │   └── search_service.py     # 联网搜索
│   │   └── routers/      # API 路由
│   └── requirements.txt
│
├── frontend/             # Electron + Vue 3 前端
│   ├── src/
│   │   ├── main/         # Electron 主进程
│   │   └── renderer/     # 渲染进程
│   │       ├── overlay/  # 悬浮窗
│   │       └── admin/    # Web 后台
│   └── package.json
│
├── config/               # 配置文件
│   └── settings.yaml.example
│
└── README.md
```

## 技术栈

**后端：**
- Python 3.10+
- FastAPI
- ChromaDB (向量数据库)
- OpenAI SDK (LLM 调用)

**前端：**
- Electron
- Vue 3
- Element Plus
- Vite

## 常见问题

### Q: 回复为空怎么办？
A: 检查 API Key 是否正确，以及网络连接是否正常。

### Q: 支持哪些直播平台？
A: 目前完整支持 B站，抖音和视频号正在测试中。

### Q: 如何上传知识库？
A: 在 Web 后台的「知识库管理」页面上传 PDF、TXT、DOCX 等格式的文档。

### Q: 可以自定义回复风格吗？
A: 可以，在系统配置中选择预设风格，或填写自定义提示词。

## 开发计划

- [x] B站弹幕获取
- [x] 意图识别
- [x] RAG 知识库检索
- [x] 联网搜索
- [x] AI 回复生成
- [x] 悬浮窗 UI
- [ ] 抖音弹幕获取
- [ ] 视频号弹幕获取
- [ ] 多主播支持
- [ ] 数据统计

## License

MIT

## 贡献

欢迎提交 Issue 和 Pull Request！
