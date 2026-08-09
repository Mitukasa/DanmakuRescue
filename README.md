# 项目结构

DanmakuRescue —— 直播弹幕 AI 辅助回答工具

## 目录

```
项目本体/
├── backend/          # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py           # FastAPI 入口
│   │   ├── config.py         # 配置管理
│   │   ├── models/           # 数据模型
│   │   ├── services/         # 业务服务
│   │   └── routers/          # API 路由
│   ├── data/                 # 数据文件
│   ├── requirements.txt
│   └── run.py                # 启动脚本
│
├── frontend/         # Electron + Vue 3 前端
│   ├── src/
│   │   ├── main/             # Electron 主进程
│   │   └── renderer/         # 渲染进程（悬浮窗 + 后台）
│   ├── package.json
│   └── vite.config.ts
│
├── config/           # 配置文件
└── docs/             # 产品文档存放
```

## 开发

### 后端

```bash
cd backend
pip install -r requirements.txt
python run.py
```

### 前端

```bash
cd frontend
npm install
npm run dev
```
