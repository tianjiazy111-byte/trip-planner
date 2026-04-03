# HelloAgents 智能旅行助手

这是按《HelloAgents》第十三章思路复刻的完整旅行助手项目。

## 结构

```text
helloagents-trip-planner/
├── backend/
└── frontend/
```

## 当前进度

- 后端：数据模型、Amap 服务、DeepSeek 服务、API 路由已落地
- 前端：页面骨架、请求层、结果页已落地
- 下一步：如果你愿意，我们继续把 MCP 工具链和更细的地图交互补到章节对齐

## 启动方式

1. 后端

```bash
cd helloagents-trip-planner/backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

2. 前端

```bash
cd helloagents-trip-planner/frontend
npm install
npm run dev
```

## 环境变量

- 后端读取 `backend/.env`
- 前端读取 `frontend/.env.local`
- Amap 前端地图需要 `VITE_AMAP_WEB_KEY` 和 `VITE_AMAP_WEB_SECRET`
- Amap 后端查询需要 `AMAP_API_KEY`
- DeepSeek 需要 `DEEPSEEK_API_KEY`
- 图片补全需要 `UNSPLASH_ACCESS_KEY`

## 学习顺序

1. 数据模型
2. Agent 编排
3. FastAPI 接口
4. Vue 页面
5. 地图、编辑、导出
