from fastapi import FastAPI
from pydantic import BaseModel
from chain import run_chain
import json

app = FastAPI()

class Query(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message ":"System Design Generator API"}

@app.post("/design")
def design_system(query: Query):

    try:

        result = run_chain(query.text)

        return {
        "status":"success",
        "data":result
    }
    except Exception as e:
        return {
            "status":"error",
            "message":str(e)
        }

    