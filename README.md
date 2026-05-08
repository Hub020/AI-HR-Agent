# AI 面试陪练馆 MVP

这是一个可运行的版本（已到第五阶段：账号与实时语音基建），包含：

- 数字人面试官问答流程（前端界面 + 简易数字人态：发言 / 聆听动画）
- 多轮追问（LLM 动态追问，失败自动回退规则）
- 实时反馈（规则评分）
- 面试报告（总分 + 雷达维度 + 7 天计划）
- 历史记录（**SQLAlchemy**：未配置时默认 **本机 PostgreSQL** `interview/interview@127.0.0.1:5432/interview`；可用 **`USE_SQLITE=1`** 或 **`DATABASE_URL=""`** 改用 SQLite，或自行设置 **`DATABASE_URL`**）
- 语音：Whisper 转写、TTS 朗读；无 Key 时浏览器听写与朗读
- **第四阶段**：WebSocket 面试通道、成长曲线 API、仪态采样、Docker / Compose
- **第五阶段**：邮箱注册 / 登录、JWT、`sessions.user_id` 绑定、`GET /api/history?mine=1`、面试与转写 WebSocket 支持 `?token=`、`/ws/asr` 整段转写与分片缓冲、浏览器流式听写（interim）

## 目录

- `backend/` FastAPI 后端（依赖清单为 **`backend/requirements.txt`**；根目录 **`requirements.txt`** 与之相同，可在项目根执行 `pip install -r requirements.txt`）
- `frontend/` 静态前端页面
- `Dockerfile` / `docker-compose.yml`（默认 PostgreSQL）/ `docker-compose.sqlite.yml`（仅 SQLite 容器）

## 快速开始

### 前置要求

- Python 3.11+
- 可选：Docker / Docker Compose（用于 PostgreSQL 容器或完整部署）
- 可选：OpenAI API Key（用于 LLM、Whisper 转写和 TTS）

### 启动方式

#### 方式一：纯本地启动（推荐，无需 Docker）

**Linux / macOS：**

```bash
# 一键启动（强制 SQLite，无需 PostgreSQL）
chmod +x start_local.sh
./start_local.sh
```

**Windows：**

```cmd
rem 双击 start_local.cmd 或在命令行执行
start_local.cmd
```

或使用 PowerShell：

```powershell
.\start_local.ps1
```

脚本会自动完成：
- 创建虚拟环境 `backend/.venv`
- 安装依赖
- 使用 SQLite 数据库（文件位于 `backend/data/interview.db`）
- 启动后端服务

启动后访问：**`http://127.0.0.1:8000/`**（静态前端由后端托管）

#### 方式二：同时启动后端 + 独立前端

```bash
chmod +x start start_all.sh
./start
```

这会启动：
- 后端 API：`http://127.0.0.1:8000`
- 独立前端：`http://127.0.0.1:5500`

#### 方式三：Docker Compose 启动（完整环境）

**使用 PostgreSQL（推荐用于生产）：**

```bash
docker compose up --build
```

**仅使用 SQLite：**

```bash
docker compose -f docker-compose.sqlite.yml up --build
```

#### 方式四：手动启动（适合开发调试）

**启动后端：**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**启动前端（独立）：**

```bash
cd frontend
python3 -m http.server 5500
```

### 数据库配置

#### 使用 SQLite（无需额外安装）

```bash
export USE_SQLITE=1
# 可选：指定数据库文件路径
export INTERVIEW_DB_PATH="/path/to/interview.db"
```

#### 使用 PostgreSQL

```bash
export DATABASE_URL="postgresql+psycopg2://用户名:密码@主机:5432/数据库名"
```

**默认配置（本机开发）：**
- 数据库：`interview`
- 用户：`interview`
- 密码：`interview`
- 主机：`127.0.0.1`（注意：不要用 `db`，仅在 Docker 网络内有效）

#### 一键启动带 PostgreSQL（本机开发）

```bash
chmod +x start_with_db.sh start start_all.sh
./start_with_db.sh
```

脚本会：
1. 启动 PostgreSQL 容器
2. 等待数据库就绪
3. 设置默认 `DATABASE_URL`
4. 启动后端和前端

### 验证启动

1. **后端健康检查**：`http://127.0.0.1:8000/health`
2. **前端访问**：`http://127.0.0.1:8000/`（后端托管）或 `http://127.0.0.1:5500`（独立前端）
3. **API 文档**：`http://127.0.0.1:8000/docs`

## Docker 跑后端 API

**默认（PostgreSQL 16 + API）**，根目录执行：

```bash
docker compose up --build
```

若 **`docker compose up --build`** 卡在 **`load metadata for docker.io/library/python:3.11-slim`**，多半是访问 Docker Hub 慢；可在项目根 **`.env`**（或 shell）里指定经代理仓库的基础镜像后再构建，例如：

```bash
PYTHON_BASE=dockerproxy.com/library/python:3.11-slim
```

然后执行 `docker compose up -d --build`（`Dockerfile` 已支持 **`PYTHON_BASE`** build-arg）。

- 数据库：`postgres:16-alpine`，用户/库均为 `interview`，密码 `interview`（仅开发用，部署请改掉）。
- API 环境变量 `DATABASE_URL=postgresql+psycopg2://interview:interview@db:5432/interview`。
- 首次启动会自动建表。

**仅 SQLite、不启 Postgres**（与上面二选一）：

```bash
docker compose -f docker-compose.sqlite.yml up --build
```

数据文件在卷内路径 `/data/interview.db`。

前端仍可本机 `python3 -m http.server 5500`，通过 `hostname:8000` 调 API 与 WebSocket。

## 认证（第五阶段）

```bash
export JWT_SECRET="请改为足够长的随机串"
# 可选，默认 168 小时
export JWT_EXP_HOURS="168"
```

- `POST /api/auth/register`：JSON `{"email","password"}`（密码至少 8 位），返回 `access_token`
- `POST /api/auth/login`：同上，返回 `access_token`
- `GET /api/auth/me`：请求头 `Authorization: Bearer <token>`

登录后调用 `POST /api/session` 等接口时携带同一请求头，会话会写入 `user_id`。  
WebSocket：`/ws/interview?token=<jwt>`、`/ws/asr?token=<jwt>`（token 可选）。

## API 概览

- `POST /api/session`：创建面试会话
- `POST /api/answer`：提交答案并拿到追问 + 实时反馈
- `GET /api/report/{session_id}`：面试结束后获取报告
- `GET /api/history`：最近面试历史；`?mine=1` 时仅返回当前登录用户的会话（需 Bearer）
- `GET /api/voice/capabilities`：是否可用服务端转写 / 朗读
- `POST /api/transcribe`：`multipart/form-data`，字段 `file`、`language`
- `POST /api/tts`：JSON `{"text":"...","voice":"nova"}`，返回 `audio/mpeg`
- `GET /api/stats/growth?candidate_name=...&role=可选&limit=40`：按姓名聚合历史报告总分，画成长曲线
- `GET /api/stats/dashboard`：用户数、会话数、报告数、数据库与语音能力摘要
- `WebSocket /ws/interview`：JSON `start` / `answer` / `interrupt` / `ping`
- `WebSocket /ws/asr`：`chunk` / `reset` / `flush`（支持 `partial` 与 `min_partial_bytes` 分片转写）

## LLM / 语音（可选）

```bash
export OPENAI_API_KEY="你的key"
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_MODEL="gpt-4o-mini"
```

同一密钥用于 LLM 追问、Whisper 与 TTS。

## 前端说明（第四 / 五阶段）

- **WebSocket 面试**：勾选后点「开始面试」走长连接；若已登录会自动在 URL 附带 `token`。可向服务端发送 `{"type":"interrupt"}` 收到 `interrupt_ack`（追问仍受单次 `answer` 处理超时限制）。
- **WebSocket 转写 `/ws/asr`**：`chunk` 累加缓冲；`{"type":"flush","partial":true,...}` 在缓冲达到 `min_partial_bytes`（默认 8000）以上时调用 Whisper 并返回 `transcript_partial` 且**不清空**缓冲；最终 `flush` 不带 `partial` 则清空。`{"type":"reset"}` 清空缓冲。
- **浏览器流式听写**：Web Speech `interimResults`，边说边出字（仅本机，不上传）。
- **成长曲线 / 仪态采样**：同第四阶段说明；**训练仪表盘**调用 `GET /api/stats/dashboard` 并绘制仪态亮度 mini 曲线（仍为轻量 heuristic，非骨骼识别）。

## 数据库迁移（Alembic）

建表 DDL 与 **`app.schema_ddl.apply_schema`** 一致；应用在 **`Storage._init_db`** 中也会调用（开发即起）。生产或 CI 可单独执行迁移以写入 **`alembic_version`**：

```bash
cd backend
source .venv/bin/activate
# 与运行时相同的环境变量（DATABASE_URL / USE_SQLITE / INTERVIEW_DB_PATH）
alembic -c alembic.ini upgrade head
```

初始修订：`alembic/versions/001_initial_schema.py`。

## 下一步建议（已部分落实）

| 原建议 | 现状 |
|--------|------|
| Whisper 流式 + 打断追问 | `/ws/asr` 支持 **`partial` flush** 分片转写；WebSocket 面试支持 **`interrupt`/`interrupt_ack`** 与 **`answer` 45s 超时**；LLM 超时可用 **`OPENAI_CHAT_TIMEOUT`**（秒）。商用真流式 ASR / 与追问生成真正并行取消仍可作为后续迭代。 |
| PostgreSQL + Alembic | **Alembic** 已接入，`001_initial_schema` 与 **`schema_ddl`** 同源；后续表结构变更请新增 revision。 |
| 骨骼 / 眼神 + 仪表盘 | **`GET /api/stats/dashboard`** + 前端「训练仪表盘」与仪态亮度曲线；专业 MediaPipe / 眼神模型可再接。 |

<img width="1273" height="983" alt="image" src="https://github.com/user-attachments/assets/583d545c-3726-45db-8302-4c7c0f373e8a" />

<img width="1225" height="966" alt="image" src="https://github.com/user-attachments/assets/abaf64c7-cb8f-409d-8cd8-7e72ae38a4e8" />


<img width="1195" height="724" alt="image" src="https://github.com/user-attachments/assets/bb054251-deca-4fa7-9969-383203136677" />

<img width="1090" height="872" alt="image" src="https://github.com/user-attachments/assets/cab1f2e1-4a70-47d8-9851-709e83c627af" />

<img width="1143" height="861" alt="image" src="https://github.com/user-attachments/assets/ecdd6a2c-8cc9-43ca-8367-5d9b15a04f8f" />

<img width="1164" height="630" alt="image" src="https://github.com/user-attachments/assets/69859f20-a229-45c3-81af-855a57ee9a76" />



"# AI-HR-Agent" 
