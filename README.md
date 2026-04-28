# AI 面试陪练馆 MVP

这是一个可运行的最小版本，包含：

- 数字人面试官问答流程（前端模拟界面）
- 多轮追问（后端状态机）
- 实时反馈（规则评分）
- 面试报告（总分 + 雷达维度 + 7 天计划）

## 目录

- `backend/` FastAPI 后端
- `frontend/` 静态前端页面

## 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端健康检查：`http://127.0.0.1:8000/health`

## 启动前端

你可以直接双击 `frontend/index.html` 打开，或在该目录启动一个静态服务：

```bash
cd frontend
python -m http.server 5500
```

浏览器访问：`http://127.0.0.1:5500`

## 一键启动（Linux/Ubuntu）

在项目根目录执行：

```bash
chmod +x start_all.sh
./start_all.sh
```

脚本会自动：

- 检查并创建 `backend/.venv`
- 安装后端依赖
- 启动后端 `8000`
- 启动前端静态服务 `5500`

## 是否可以不执行 `python -m http.server 5500`

可以直接打开本地文件：`frontend/index.html`。  
但更推荐使用 `http.server`，因为浏览器对 `file://` 场景的策略更严格，部分环境下可能影响 `fetch` 请求稳定性。

## API 概览

- `POST /api/session`：创建面试会话
- `POST /api/answer`：提交答案并拿到追问 + 实时反馈
- `GET /api/report/{session_id}`：面试结束后获取报告

## 下一步建议

1. 接入真实 ASR/TTS，实现语音面试。
2. 接入 LLM 作为追问引擎，替换规则模板。
3. 加入摄像头行为分析（眼神、姿态）与可视化反馈。
4. 将报告写入数据库并提供历史对比成长曲线。
