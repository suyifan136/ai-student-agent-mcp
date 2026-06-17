import sys
sys.path.insert(0, '.')
from app.tools.weather_tool import get_weather
r = get_weather('Beijing','metric')
print(type(r))
import json
print(json.dumps(r, ensure_ascii=False, indent=2))
