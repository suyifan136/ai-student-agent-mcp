import requests
r = requests.post('http://127.0.0.1:8001/function_call', json={"name":"get_weather","arguments":{"city":"Beijing","units":"metric"}})
print(r.status_code)
print(r.text)
