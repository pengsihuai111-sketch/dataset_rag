# dataset_rag

本项目是一个面向产品文档/说明书的本地知识库 RAG 系统，支持文件导入、Markdown/PDF 解析、图片上传到 MinIO、文本切片、BGE-M3 向量化、Milvus 入库，以及基于本地知识库和 Web Search MCP 的问答查询。

## 功能概览

- 文件导入：支持通过页面上传 PDF/MD 文件。
- 文档处理：PDF 转 Markdown、Markdown 图片处理、文本切片。
- 向量入库：使用 BGE-M3 生成 dense/sparse 向量，写入 Milvus。
- 商品名识别：识别文档主体商品名，并写入 `kb_item_names` 集合。
- 查询问答：支持商品名确认、本地向量检索、HyDE 检索、Web Search MCP、RRF 融合、rerank 和答案生成。
- 前端页面：导入页面和聊天页面均由 FastAPI 静态路由提供。

## 项目结构

```text
dataset_rag/
├── app/
│   ├── import_process/        # 文件导入流程
│   │   ├── api/               # 导入服务接口
│   │   ├── agent/             # 导入 LangGraph 流程与节点
│   │   └── page/              # import.html
│   ├── query_process/         # 查询问答流程
│   │   ├── api/               # 查询服务接口
│   │   ├── agent/             # 查询 LangGraph 流程与节点
│   │   └── page/              # chat.html
│   ├── clients/               # Milvus、MinIO、MongoDB、Neo4j 客户端
│   ├── conf/                  # 配置读取
│   ├── core/                  # 日志、Prompt 加载等核心工具
│   ├── lm/                    # LLM、Embedding、Reranker 工具
│   └── utils/                 # 通用工具
├── prompts/                   # Prompt 模板
├── test/                      # 测试代码
├── pyproject.toml             # Python 依赖
└── uv.lock                    # uv 锁文件
```

## 环境要求

- Python 3.11+
- Milvus
- MinIO
- MongoDB
- Neo4j，可选，按图谱流程实际使用情况配置
- DashScope WebSearch MCP，可选，用于联网搜索
- BGE-M3 / BGE Reranker 模型文件或可访问的模型缓存

## 安装依赖

推荐使用 `uv`：

```powershell
cd D:\agent\学习代码\掌柜智库项目\dataset_rag
uv sync
```

如果你已经有 `.venv`，也可以直接使用当前虚拟环境。

## 配置环境变量

复制示例配置文件：

```powershell
copy .env.example .env
```

然后根据你的服务器地址、账号和 API Key 修改 `.env`。

注意：`.env` 包含密钥和服务地址，已经被 `.gitignore` 忽略，不要上传到 GitHub。

## 启动服务

### 1. 启动导入服务

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.import_process.api.file_import_sercice:app --host 127.0.0.1 --port 8000
```

访问导入页面：

```text
http://127.0.0.1:8000/import.html
```

主要接口：

```text
POST http://127.0.0.1:8000/upload
GET  http://127.0.0.1:8000/status/{task_id}
```

### 2. 启动查询服务

新开一个 PowerShell 窗口：

```powershell
cd D:\agent\学习代码\掌柜智库项目\dataset_rag
.\.venv\Scripts\python.exe -m uvicorn app.query_process.api.query_service:app --host 127.0.0.1 --port 8001
```

访问聊天页面：

```text
http://127.0.0.1:8001/chat.html
```

健康检查：

```text
http://127.0.0.1:8001/health
```

主要接口：

```text
POST http://127.0.0.1:8001/query
GET  http://127.0.0.1:8001/stream/{session_id}
GET  http://127.0.0.1:8001/history/{session_id}
DELETE http://127.0.0.1:8001/history/{session_id}
```

查询服务首次启动会加载模型和依赖，可能需要几十秒。看到下面日志才表示启动完成：

```text
Application startup complete.
Uvicorn running on http://127.0.0.1:8001
```

## Milvus 集合说明

项目主要使用两个集合：

- `CHUNKS_COLLECTION`：文档切片集合，包含 `chunk_id`、`content`、`title`、`file_title`、`item_name`、`dense_vector`、`sparse_vector` 等字段。
- `ITEM_NAME_COLLECTION`：商品名集合，用于查询阶段确认用户提问对应的商品。

`dense_vector` 和 `sparse_vector` 用于向量检索；`file_title` 和 `item_name` 是标量字段，可用于过滤和展示。

## 常用 Git 命令

第一次提交：

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/你的用户名/dataset_rag.git
git push -u origin main
```

后续更新：

```powershell
git add .
git commit -m "Update project"
git push
```

## 注意事项

- 不要提交 `.env`、`.venv/`、`logs/`、`output/` 等本地文件。
- 如果文档包含隐私数据，建议继续忽略 `doc/` 目录。
- MinIO 的 `MINIO_ENDPOINT` 应填写 API 端口，不要填写控制台端口，也不要带 URL 路径。
- 查询服务如果卡在 TensorFlow/oneDNN warning，通常是在加载模型，继续等待启动完成日志即可。
