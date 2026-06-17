import json
from fastapi import FastAPI
from fastapi.testclient import TestClient
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.main import app

client = TestClient(app)


def test_functions_endpoint():
    resp = client.get("/functions")
    assert resp.status_code == 200
    data = resp.json()
    assert "functions" in data
    names = [f["name"] for f in data["functions"]]
    assert "read_pdf" in names
    assert "get_weather" in names


def test_function_call_weather_object_arguments():
    resp = client.post(
        "/function_call",
        json={"name": "get_weather", "arguments": {"city": "Beijing", "units": "metric"}},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["result"]["city"] == "Beijing"


def test_function_call_weather_string_arguments():
    resp = client.post(
        "/function_call",
        json={"name": "get_weather", "arguments": json.dumps({"city": "Beijing", "units": "metric"})},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert data["result"]["city"] == "Beijing"
