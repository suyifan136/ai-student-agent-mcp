# Vibe Agent (PDF Reader + Weather Tool)

这是一个本地 FastAPI 示例项目，演示如何构建一个基于“函数调用 / MCP 风格”的工具适配层。

## 主要功能

- `FastAPI` 服务入口
- `function_call` 端点，用于接收函数名与参数并路由到对应工具
- `get_weather`：调用 OpenWeatherMap 获取天气数据
- `read_pdf`：从 PDF 文件中提取文本
- `GET /functions`：返回可用函数元数据

## 项目结构

- `app/main.py`：FastAPI 应用和函数路由逻辑
- `app/models.py`：Pydantic 数据模型与参数校验
- `app/tools/weather_tool.py`：天气查询实现
- `app/tools/pdf_tool.py`：PDF 文本读取实现
- `tests/`：接口与工具测试
- `scripts/`：调试/演示脚本
- `samples/`：示例 PDF 文件

## 快速开始

1. 创建并激活虚拟环境（Windows 示例）：

```powershell
python -m venv venv
.
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. 复制并配置环境变量：

```powershell
Copy-Item .env.example .env
```

然后编辑 `.env`，填入你的 `OPENWEATHER_API_KEY`。

3. 启动服务：

```powershell
uvicorn app.main:app --reload --port 8000
```

服务默认运行在 `http://127.0.0.1:8000`。

## 环境变量

- `OPENWEATHER_API_KEY`：OpenWeatherMap API Key
- `PORT`：可选，服务端口

## API 说明

### GET /health

简单健康检查。

### GET /functions

返回当前支持的函数列表及参数 JSON schema。

### POST /function_call

函数调用适配端点。

请求 body 示例：

```json
{
  "name": "get_weather",
  "arguments": {
    "city": "Beijing",
    "units": "metric"
  }
}
```

支持函数：

- `get_weather`
- `read_pdf`

### POST /upload_pdf

上传 PDF 文件到服务器。

PowerShell 示例：

```powershell
$file = Get-Item .\samples\example.pdf
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/upload_pdf' -Method Post -InFile $file.FullName -ContentType 'application/pdf'
```

### POST /pdf/read

读取已上传 PDF 的文本内容。

请求 body 示例：

```json
{
  "file_path": "uploads/example.pdf",
  "start_page": 1,
  "end_page": 2
}
```

## 使用示例

### 查询天气

```bash
curl -X POST "http://127.0.0.1:8000/function_call" \
  -H "Content-Type: application/json" \
  -d '{"name":"get_weather","arguments":{"city":"Beijing","units":"metric"}}'
```

### 读取 PDF

```bash
curl -X POST "http://127.0.0.1:8000/function_call" \
  -H "Content-Type: application/json" \
  -d '{"name":"read_pdf","arguments":{"file_path":"uploads/example.pdf","start_page":1,"end_page":2}}'
```

### PowerShell 推荐方式

为了避免 PowerShell 对 JSON 的额外解析，建议使用 `Invoke-RestMethod`，并通过 `ConvertTo-Json` 查看完整结果：

```powershell
$response = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/function_call' -Method Post -ContentType 'application/json' -Body '{"name":"get_weather","arguments":{"city":"Beijing","units":"metric"}}'
$response | ConvertTo-Json -Depth 10
```

如果你使用 `curl`，请调用系统自带的 `curl.exe`：

```powershell
curl.exe -s -X POST "http://127.0.0.1:8000/function_call" -H "Content-Type: application/json" -d '{"name":"get_weather","arguments":{"city":"Beijing","units":"metric"}}'
```

## 运行测试

```powershell
pytest
```

## 需要保留的文件

- `app/`：核心应用代码
- `requirements.txt`：依赖列表
- `README.md`：项目说明
- `tests/`：自动化测试
- `scripts/`：调试与示例脚本
- `samples/`：示例 PDF
- `.gitignore`：忽略本地临时文件
- `.env.example`：环境变量模板

## 不应提交到 GitHub

- `venv/`
- `.env`
- `uploads/`
- `.pytest_cache/`
- `example_pdf_result.json`

---

如果你还想，我可以继续帮你把 `README.md` 再精简成一个更适合 GitHub 首页的版本。