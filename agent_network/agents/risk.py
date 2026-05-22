from fastapi import FastAPI
import requests
from llm import ask_llm

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"
BROKER_URL = "http://127.0.0.1:9100/send"

AGENT_NAME = "risk"
AGENT_URL = "http://127.0.0.1:8003"


@app.on_event("startup")
def register():
    requests.post(REGISTRY_URL, json={
        "name": AGENT_NAME,
        "url": AGENT_URL
    })
    print(f"[{AGENT_NAME}] 已注册到 registry")


@app.get("/")
def home():
    return {"message": "Risk is running"}


@app.post("/message")
def receive_message(message: dict):
    print(f"[Risk] 收到消息: {message}")

    if message["msg_type"] == "subtask":
        question = message["content"]["question"]

        answer = ask_llm(
            system_prompt="你是一个风险分析AI Agent。对于复杂任务，请分析可能的难点、限制条件、执行风险、资源问题和注意事项。回答要通用、自然、具体，不要默认把所有任务都理解成线下活动。",
            user_prompt=question
        )

        result = {
            "sender": "risk",
            "receiver": "judge",
            "task_id": message["task_id"],
            "msg_type": "result",
            "content": {
                "role": "risk",
                "answer": answer
            }
        }

        requests.post(BROKER_URL, json=result)
        return {"status": "risk analysis done"}

    return {"status": "risk received unknown msg_type"}