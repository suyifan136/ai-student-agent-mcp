from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import ValidationError
from typing import Any, Dict, Optional, List
import json
import os

from dotenv import load_dotenv
from .models import FunctionCallRequest, FunctionCallResponse, PDFReadParams, WeatherParams
from .tools.pdf_tool import read_pdf_text
from .tools.weather_tool import get_weather
from pathlib import Path
import shutil

load_dotenv(override=True)

app = FastAPI(title="Vibe Agent (MCP-like) Adapter")

# 简单函数注册表（包含描述，用于导出给 LLM 的函数元数据）
function_registry = {
    "read_pdf": {
        "func": read_pdf_text,
        "model": PDFReadParams,
        "description": "Read text from a local PDF file and return merged text and metadata.",
        "examples": [{"file_path": "uploads/example.pdf", "start_page": 1, "end_page": 1}],
    },
    "get_weather": {
        "func": get_weather,
        "model": WeatherParams,
        "description": "Query current weather for a city using OpenWeatherMap.",
        "examples": [{"city": "Beijing", "units": "metric"}],
    },
}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/function_call")
async def function_call(req: FunctionCallRequest) -> FunctionCallResponse:
    if req.name not in function_registry:
        raise HTTPException(status_code=404, detail="未知函数")

    entry = function_registry[req.name]
    Model = entry.get("model")
    func = entry["func"]

    # 校验参数
    try:
        parsed_args = req.arguments
        if isinstance(parsed_args, str):
            parsed_args = json.loads(parsed_args)
        params = Model(**parsed_args) if Model is not None else parsed_args
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"arguments must be valid JSON string: {e}")

    try:
        if isinstance(params, dict):
            result = func(**params)
        else:
            result = func(**params.dict())
    except Exception as e:
        return FunctionCallResponse(ok=False, error=str(e))

    return FunctionCallResponse(ok=True, result=result)


@app.get("/functions")
async def list_functions():
    """Return available functions metadata (name, description, parameters JSON Schema)."""
    out = []
    for name, entry in function_registry.items():
        Model = entry.get("model")
        schema = Model.schema() if Model is not None else {}
        func_meta = {
            "name": name,
            "description": entry.get("description", ""),
            "parameters": schema,
        }
        if entry.get("examples"):
            func_meta["examples"] = entry["examples"]
        out.append(func_meta)
    return {"functions": out}


@app.get("/debug_env")
async def debug_env():
    import os
    key = os.getenv("OPENWEATHER_API_KEY")
    return {"has_key": bool(key), "preview": (key[:6] + "...") if key else None, "env_PORT": os.getenv("PORT")}


@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload a PDF file and store it under ./uploads. Returns stored file path."""
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    filename = Path(file.filename).name
    dest = uploads_dir / filename
    try:
        with dest.open("wb") as f:
            shutil.copyfileobj(file.file, f)
    finally:
        file.file.close()
    return {"file_path": str(dest), "filename": filename}


@app.post("/pdf/read")
async def pdf_read(params: PDFReadParams, chunk_size: Optional[int] = 0, summary: Optional[bool] = False):
    """Read text from an uploaded PDF (by path). Returns chunks and optional naive summary.

    - `params.file_path` should point to a file previously uploaded (or any accessible PDF path).
    - `chunk_size` (chars): if >0, splits the extracted text into chunks of roughly that many characters.
    - `summary`: if true, returns a short prefix-based summary.
    """
    if not params.file_path:
        raise HTTPException(status_code=400, detail="file_path is required")
    try:
        result = read_pdf_text(params.file_path, params.start_page, params.end_page)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    text = result.get("text", "")
    chunks: List[str] = []
    if chunk_size and chunk_size > 0:
        for i in range(0, len(text), chunk_size):
            chunks.append(text[i : i + chunk_size])
    else:
        chunks = [text]

    summ = None
    if summary:
        summ = text[:500] + ("..." if len(text) > 500 else "")

    return {
        "file_path": params.file_path,
        "pages_read": result.get("pages_read"),
        "chunks": chunks,
        "summary": summ,
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
