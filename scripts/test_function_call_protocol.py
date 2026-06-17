import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

print('cwd=', os.getcwd())
print('sys.path[0]=', sys.path[0])

resp = client.get('/functions')
print('functions status', resp.status_code)
print(json.dumps(resp.json(), ensure_ascii=False, indent=2))

resp2 = client.post('/function_call', json={'name': 'get_weather', 'arguments': {'city': 'Beijing', 'units': 'metric'}})
print('call1', resp2.status_code)
print(json.dumps(resp2.json(), ensure_ascii=False, indent=2))

resp3 = client.post('/function_call', json={'name': 'get_weather', 'arguments': json.dumps({'city': 'Beijing', 'units': 'metric'})})
print('call2', resp3.status_code)
print(json.dumps(resp3.json(), ensure_ascii=False, indent=2))
