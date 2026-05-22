from fastapi import FastAPI
import requests

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"
BROKER_URL = "http://127.0.0.1:9100/send"

AGENT_NAME = "researcher"
AGENT_URL = "http://127.0.0.1:8002"


@app.on_event("startup")
def register():
    requests.post(REGISTRY_URL, json={
        "name": AGENT_NAME,
        "url": AGENT_URL
    })
    print(f"[{AGENT_NAME}] 已注册到 registry")


@app.get("/")
def home():
    return {"message": "Researcher is running"}


@app.post("/message")
def receive_message(message: dict):
    print(f"[Researcher] 收到消息: {message}")

    if message["msg_type"] == "subtask":
        question = message["content"]["question"]

        result = {
            "sender": "researcher",
            "receiver": "judge",
            "task_id": message["task_id"],
            "msg_type": "result",
            "content": {
                "role": "research",
                "answer": f"针对任务“{question}”，建议采用线上宣传、线下摆点、抽奖互动、朋友圈转发集赞等方式提升参与度。"
            }
        }

        requests.post(BROKER_URL, json=result)
        return {"status": "research done"}

    return {"status": "researcher received unknown msg_type"}