# HelloAgents 智能旅行助手

一个基于 `HelloAgents` 第十三章思路完成的全栈旅行规划项目。

项目提供从城市偏好输入、智能体协作生成、真实地图路线、天气与预算展示，到行程编辑、图片导出、PDF 导出的完整体验，目标是做成接近商业化水准的智能旅行产品原型。

## 在线能力

- 多 Agent 协作生成旅行计划
- FastAPI 后端编排行程、天气、景点、酒店、餐饮数据
- Vue 3 + TypeScript 前端结果页
- 高德地图真实路线规划与分段路书
- 天气动画、预算面板、每日时间线
- 行程编辑、图片导出、PDF 导出
- 城市地标主视觉与景点/住宿图片补全

## 技术栈

- 前端：Vue 3、TypeScript、Vite、Ant Design Vue
- 后端：FastAPI、Pydantic、Requests
- 大模型：DeepSeek
- 地图与位置服务：高德开放平台
- 图片：Unsplash

## 项目结构

```text
helloagents-trip-planner/
├─ backend/
│  ├─ app/
│  │  ├─ agents/
│  │  ├─ api/
│  │  ├─ models/
│  │  └─ services/
│  ├─ .env.example
│  ├─ requirements.txt
│  └─ run.py
├─ frontend/
│  ├─ src/
│  │  ├─ router/
│  │  ├─ services/
│  │  ├─ styles/
│  │  ├─ types/
│  │  └─ views/
│  ├─ .env.example
│  ├─ package.json
│  └─ vite.config.ts
└─ README.md
```

## 核心页面

- 规划页：填写城市、日期、偏好、预算、出行方式
- 执行态：展示多 Agent 协作中的动态工作状态
- 结果页：展示概览、预算、天气、地图、路线分段、每日行程
- 编辑态：支持删除景点、调整顺序、即时刷新路线与卡片联动

## 快速开始

### 1. 启动后端

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

启动后访问：

- 前端：`http://127.0.0.1:5173`
- 后端：`http://127.0.0.1:8000`

## 环境变量

### 后端 `backend/.env`

可参考 [backend/.env.example](/D:/AI-Code-Project/AI-agnt-learning/intellectual-assistant/helloagents-trip-planner/backend/.env.example)

必填项：

- `DEEPSEEK_API_KEY`
- `AMAP_API_KEY`
- `UNSPLASH_ACCESS_KEY`

可选项：

- `OPENAI_API_KEY`
- `DEEPSEEK_BASE_URL`
- `DEEPSEEK_MODEL`

### 前端 `frontend/.env.local`

可参考 [frontend/.env.example](/D:/AI-Code-Project/AI-agnt-learning/intellectual-assistant/helloagents-trip-planner/frontend/.env.example)

必填项：

- `VITE_API_BASE_URL`
- `VITE_AMAP_WEB_KEY`
- `VITE_AMAP_WEB_SECRET`

## 主要能力说明

### 1. 多 Agent 规划链路

- `AttractionSearchAgent`：负责景点搜索
- `WeatherQueryAgent`：负责天气查询
- `HotelAgent`：负责住宿推荐
- `PlannerAgent`：负责汇总与生成最终行程

### 2. 地图与路线

- 支持按天查看真实路线
- 支持路线分段卡片展开
- 支持卡片与地图联动高亮
- 支持编辑行程后即时刷新路线

### 3. 图片策略

- 热门城市优先使用固定地标图库
- 其他城市走搜索兜底
- 景点和酒店图片带关键词匹配与回退逻辑

## 当前完成度

已经完成：

- 前后端完整联调
- 真实天气 / 景点 / 酒店 / 餐饮数据接入
- 结果页商业化视觉升级
- 地图路线分段展示
- 行程编辑与导出能力
- 热门城市地标白名单图库

后续可继续增强：

- 地图巡航动画
- 打印专用排版
- 更完整的城市地标图库
- 自有 CDN / 商用素材替换

## 说明

- 仓库默认不提交本地密钥、日志、构建产物和调试截图
- 如果要正式商用，建议把当前示例图片进一步替换为你自己的可商用图库或 CDN 资源
