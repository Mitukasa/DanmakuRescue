# DanmakuRescue

<div align="center">

**直播弹幕 AI 助手** / Real-time AI Assistant for Live Streamers

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-red.svg)](https://www.gnu.org/licenses/gpl-3.0.html)
[![Platform](https://img.shields.io/badge/platform-Windows%20|%20macOS%20|%20Linux-lightgrey.svg)]()

[English Docs](#english-documentation)

</div>

---

## 演示 / Demo

![功能演示](screenshot.png)

如上图所示：左侧显示实时弹幕，中间显示 AI 生成的回复，右侧显示弹幕详细信息。

> As shown above: Left panel shows real-time danmaku, center shows AI-generated replies, right shows danmaku details.

---

## 联系 / Contact

加入 QQ 群获取更新和技术支持：**1029467100**

---

## English Documentation

### Overview

**DanmakuRescue** is an open-source real-time AI assistant tool designed for live streamers. It automatically captures live chat messages, intelligently identifies questions, retrieves relevant knowledge from your product database or the web, and generates concise, natural replies displayed in a transparent overlay window.

### Features

- 🎯 **Multi-Platform Support** — Bilibili (stable), Douyin & WeChat Video (beta)
-  **Smart Intent Recognition** — Automatically categorizes messages as Product Questions, General Knowledge, or Chit-chat
- 📚 **RAG Knowledge Base** — Upload product manuals, FAQs, and documents for AI retrieval
-  **Web Search** — Automatically searches the web when answers aren't in the knowledge base
- 💬 **AI Reply Generation** — Generates concise, natural replies using DeepSeek and other LLMs
- 🖥️ **Transparent Overlay** — Always-on-top transparent window that doesn't obstruct the stream
- 🎨 **Multiple Styles** — Natural, Professional, Humorous, and Custom reply styles

### Tech Stack

**Backend:**
- Python 3.10+
- FastAPI
- ChromaDB (Vector Database)
- OpenAI SDK (LLM Integration)

**Frontend:**
- Electron
- Vue 3 + TypeScript
- Element Plus UI
- Vite

### Quick Start

#### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- A DeepSeek API key ([Get one here](https://platform.deepseek.com/))

#### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Mitukasa/DanmakuRescue.git
   cd DanmakuRescue
   ```

2. **Install backend dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies:**
   ```bash
   cd frontend
   npm install
   ```

4. **Configure your API key:**
   ```bash
   cp config/settings.yaml.example config/settings.yaml
   ```
   
   Edit `config/settings.yaml`:
   ```yaml
   llm:
     provider: deepseek
     api_key: "your-api-key-here"
     model: deepseek-chat
   ```

#### Usage

1. **Start the backend:**
   ```bash
   cd backend
   python run.py
   ```

2. **Start the web dashboard (new terminal):**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Start the overlay window (new terminal):**
   ```bash
   cd frontend
   npm run electron:dev
   ```

4. **Open the dashboard** at http://127.0.0.1:3000

5. **Configure your live room** in Dashboard → Platform Settings → Enter room number

6. **Upload knowledge base** (optional) in Knowledge Management → Upload product documents

7. **Use the overlay:** Select danmaku → Click "Generate Reply" → AI generates responses

### Project Structure

```
DanmakuRescue/
── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── main.py       # FastAPI entry point
│   │   ├── config.py     # Configuration management
│   │   ├── models/       # Data models
│   │   ├── services/     # Business logic
│   │   │   ├── llm_service.py        # LLM integration
│   │   │   ├── intent_service.py     # Intent classification
│   │   │   ├── rag_service.py        # RAG retrieval
│   │   │   ├── danmaku_service.py    # Danmaku capture
│   │   │   └── search_service.py     # Web search
│   │   └── routers/      # API endpoints
│   └── requirements.txt
│
├── frontend/             # Electron + Vue 3 frontend
│   ├── src/
│   │   ├── main/         # Electron main process
│   │   └── renderer/     # Renderer process
│   │       ├── overlay/  # Transparent overlay window
│   │       ── admin/    # Web dashboard
│   ── package.json
│
├── config/               # Configuration files
│   └── settings.yaml.example
│
└── README.md
```

### Configuration

See `config/settings.yaml.example` for all available options.

### Roadmap

- [x] Bilibili danmaku capture
- [x] Intent recognition
- [x] RAG knowledge base retrieval
- [x] Web search integration
- [x] AI reply generation
- [x] Transparent overlay UI
- [ ] Douyin danmaku capture
- [ ] WeChat Video danmaku capture
- [ ] Multi-streamer support
- [ ] Analytics dashboard

### Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

**You must:**
- Include the original copyright notice
- Disclose source when distributing
- State changes made to the code
- License modifications under GPL-3.0
- **Cannot use for commercial purposes**

---

## 中文文档

### 项目简介

**DanmakuRescue（弹幕救场）** 是一款开源的实时 AI 直播助手工具。它能自动获取直播间弹幕，智能识别观众问题，从产品知识库或互联网中检索相关信息，并生成简洁自然的回复，通过透明悬浮窗展示给主播。

### 功能特性

- 🎯 **多平台支持** — B站（稳定）、抖音、视频号（测试中）
- 🧠 **智能意图识别** — 自动区分产品问题、通用知识、闲聊
- 📚 **RAG 知识库** — 上传产品说明书、FAQ 等文档，AI 智能检索
- 🔍 **联网搜索** — 知识库没有的内容自动联网搜索补充
- 💬 **AI 回复生成** — 基于 DeepSeek 等大模型生成自然回复
- ️ **透明悬浮窗** — 始终置顶的透明窗口，不影响直播画面
- 🎨 **多风格支持** — 自然、专业、幽默、自定义等多种回复风格

### 快速开始

#### 前置要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- DeepSeek API Key（[点击获取](https://platform.deepseek.com/)）

#### 安装步骤

1. **克隆仓库：**
   ```bash
   git clone https://github.com/Mitukasa/DanmakuRescue.git
   cd DanmakuRescue
   ```

2. **安装后端依赖：**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **安装前端依赖：**
   ```bash
   cd frontend
   npm install
   ```

4. **配置 API Key：**
   ```bash
   cp config/settings.yaml.example config/settings.yaml
   ```
   
   编辑 `config/settings.yaml`：
   ```yaml
   llm:
     provider: deepseek
     api_key: "你的API Key"
     model: deepseek-chat
   ```

#### 使用教程

1. **启动后端：**
   ```bash
   cd backend
   python run.py
   ```

2. **启动 Web 后台（新窗口）：**
   ```bash
   cd frontend
   npm run dev
   ```

3. **启动悬浮窗（新窗口）：**
   ```bash
   cd frontend
   npm run electron:dev
   ```

4. **打开后台界面** http://127.0.0.1:3000

5. **配置直播间**：系统配置 → 平台配置 → 填写房间号

6. **上传知识库**（可选）：知识库管理 → 上传产品资料

7. **使用悬浮窗**：勾选弹幕 → 点击「生成回复」→ AI 生成回复

### 技术栈

**后端：**
- Python 3.10+
- FastAPI
- ChromaDB (向量数据库)
- OpenAI SDK (LLM 调用)

**前端：**
- Electron
- Vue 3 + TypeScript
- Element Plus UI
- Vite

### 项目结构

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
│   │       ├── overlay/  # 透明悬浮窗
│   │       └── admin/    # Web 后台
│   └── package.json
│
├── config/               # 配置文件
│   └── settings.yaml.example
│
└── README.md
```

### 开发计划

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

### 贡献

欢迎提交 Issue 和 Pull Request！

### 许可证

本项目采用 GNU General Public License v3.0 (GPL-3.0) 许可证 - 详见 [LICENSE](LICENSE) 文件。

**你必须：**
- 保留原始版权声明
- 分发时公开源代码
- 说明对代码的修改
- 修改后的代码同样使用 GPL-3.0 许可证
- **不可用于商业用途**
