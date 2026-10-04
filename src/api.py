from time import sleep
from typing import Generator
from fastapi import FastAPI


app = FastAPI()

@app.get('/')
def read_root() -> dict[str, str]:
	return {"hello": "world"}

@app.get('/example/v1/counter')
def example(name: str, age: int) -> dict[str, int]:
	if len(name) > 10:
		raise ValueError("the name is longer then 10 chars")
	if age < 0 or age > 100:
		raise ValueError("the age is invalid!")
	return {name: age}