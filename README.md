# 客服工单分流智能体系统

一个面向客服部门的智能化工单处理系统，实现工单自动分类、优先级判断、FAQ智能问答和分流路由功能。

## 技术栈

- **后端**: Python 3.10+ / FastAPI / SQLAlchemy / MySQL
- **前端**: React 18 + TypeScript / Ant Design / Tailwind CSS
- **AI能力**: 大语言模型 (支持 OpenAI API / 本地模型)

## 核心功能

- 🔍 **工单自动分类** - 自动识别工单类型和所属生产线
- ⚡ **优先级判断** - 多维度评估工单紧急程度
- 🤖 **FAQ智能问答** - 基于大语言模型的智能答复
- 📋 **智能分流** - 自动分配到对应客服组
- 👤 **转人工升级** - 支持人工介入处理

## 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0+

### 后端启动

```bash
cd backend
pip install -r requirements.txt
python init_db.py  # 初始化数据库
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

## 项目结构

```
├── backend/                 # Python后端
│   ├── app/
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   ├── schemas/       # Pydantic模型
│   │   ├── services/      # 业务逻辑
│   │   └── main.py        # 应用入口
│   └── requirements.txt
│
├── frontend/               # React前端
│   ├── src/
│   │   ├── api/           # API调用
│   │   ├── components/    # 组件
│   │   ├── pages/         # 页面
│   │   ├── store/         # 状态管理
│   │   └── App.tsx
│   └── package.json
│
└── README.md
```

## 配置说明

### 后端环境变量

在 `backend/` 目录创建 `.env` 文件：

```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/ticket_agent
LLM_PROVIDER=openai  # 或 "local"
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-3.5-turbo
```

### LLM模型配置

支持以下模式：
- **OpenAI**: 使用 OpenAI GPT API
- **Local**: 使用本地部署的模型（如 ChatGLM、Qwen）

## API文档

启动服务后访问: http://localhost:8000/docs

## 许可证

MIT License
