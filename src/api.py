from time import sleep
from typing import Generator
from fastapi import FasetAPI


app = FasetAPI()

@app.get('/')
def read_root() -> dict[str, str]:
	return {"hello": "world"}

@app.get('/example/v1/counter')
def counter() -> Generator | str:
	for i in range(10):
		yield i
		sleep(100)

	return "Hamza is the best dev."