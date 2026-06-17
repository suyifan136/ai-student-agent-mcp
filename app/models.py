from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
import json

class PDFReadParams(BaseModel):
    file_path: str = Field(..., description="本地 PDF 文件路径")
    start_page: Optional[int] = Field(None, description="起始页（从1开始），为空则从头开始")
    end_page: Optional[int] = Field(None, description="结束页（从1开始且包含），为空则读到尾")

class WeatherParams(BaseModel):
    city: str = Field(..., description="查询城市名称")
    units: Optional[str] = Field("metric", description="单位，可选 'metric' 或 'imperial'")

class FunctionCallRequest(BaseModel):
    name: str
    arguments: Any

    @validator('arguments', pre=True)
    def parse_arguments(cls, value):
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError as e:
                raise ValueError(f"arguments must be valid JSON string or object: {e}")
        return value

class FunctionCallResponse(BaseModel):
    ok: bool
    result: Optional[Any] = None
    error: Optional[str] = None
