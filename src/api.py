from fastapi import FastAPI
from pydantic import BaseModel

from repondre import repondre


class Question(BaseModel):
    question: str


app = FastAPI()


@app.post("/ask")
def ask(donnees: Question):
    answer = repondre(donnees.question)
    return answer