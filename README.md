# DanmakuRescue

<div align="center">

**直播弹幕 AI 助手**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-red.svg)](https://www.gnu.org/licenses/gpl-3.0.html)

</div>

---

## 简介

DanmakuRescue 是一款为直播场景设计的 AI 辅助工具。当观众在弹幕中提问，而主播一时答不上来时，它可以实时生成简洁的回复，显示在悬浮窗中供主播参考。

工作流程很简单：系统实时获取直播间弹幕，智能识别观众的问题类型，从你的产品资料库或互联网中检索相关信息，然后由大模型生成自然的回复。整个过程在秒级内完成。

## 截图

![功能演示](screenshot.png)

左侧为实时弹幕列表，中间为 AI 生成的回复，右侧为弹幕详情。

## 功能

### 已完成

- **B站弹幕实时获取** — 通过 blivedm 直连 B站直播间
- **智能意图识别** — 自动区分产品问题、通用知识、闲聊
- **RAG 知识库** — 上传产品说明书、FAQ 等文档，支持 PDF、TXT 格式，自动分段与向量化
- **联网搜索** — 知识库没有的内容自动通过 DuckDuckGo 联网补充
- **AI 回复生成** — 支持 DeepSeek、OpenAI、通义千问等主流模型
- **悬浮窗 UI** — 可勾选弹幕、批量生成回复
- **多风格回复** — 自然、专业、幽默、自定义提示词

### 待完善

- **透明悬浮窗** — 当前为不透明窗口，后续将实现半透明亚克力效果
- **抖音弹幕获取** — 代码已编写，基于 protobuf 协议直连，待充分测试
- **视频号弹幕获取** — 同上
- **多主播支持** — 多人协作场景
- **数据统计** — 回答命中率、高频问题排行等

## 快速开始

### 环境要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- DeepSeek API Key（[点击申请](https://platform.deepseek.com/)）

### 安装

```bash
git clone https://github.com/Mitukasa/DanmakuRescue.git
cd DanmakuRescue

# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

### 配置

```bash
cp config/settings.yaml.example config/settings.yaml
```

编辑 `config/settings.yaml`，填写你的 API Key：

```yaml
llm:
  provider: deepseek
  api_key: "sk-xxxxxxxx"
  model: deepseek-chat
```

### 启动

需要同时运行三个进程：

```bash
# 终端 1：后端 API 服务
cd backend
python run.py

# 终端 2：Web 管理后台
cd frontend
npm run dev

# 终端 3：悬浮窗
cd frontend
npm run electron:dev
```

启动后打开 http://127.0.0.1:3000 进入 Web 后台，配置直播间号，上传产品资料（可选），即可开始使用。

## 技术栈

- 后端：Python / FastAPI / ChromaDB / OpenAI SDK
- 前端：Electron / Vue 3 / TypeScript / Element Plus

## 项目结构

```
DanmakuRescue/
├── backend/              # Python 后端
│   └── app/
│       ├── services/     # 业务逻辑（LLM、意图识别、RAG、弹幕获取、搜索）
│       └── routers/      # API 路由
├── frontend/             # Electron 前端
│   ── src/renderer/
│       ├── overlay/      # 悬浮窗
│       └── admin/        # Web 后台
├── config/               # 配置模板
└── LICENSE
```

## 许可证

本项目采用 GPL-3.0 许可证。允许自由使用、修改和分发，但修改后的代码必须同样开源，且不得用于商业用途。详见 [LICENSE](LICENSE) 文件。

## 交流

欢迎加入 QQ 群 **1029467100**。无论是反馈问题、提出建议，还是想参与开发，都非常欢迎。感谢每一位关注这个项目的朋友。
