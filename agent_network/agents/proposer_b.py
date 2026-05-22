from fastapi import FastAPI
import requests
from llm import ask_llm

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"
BROKER_URL = "http://127.0.0.1:9100/send"

AGENT_NAME = "proposer_b"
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
    return {"message": "Proposer B is running"}


@app.post("/message")
def receive_message(message: dict):
    print(f"[Proposer B] 收到消息: {message}")

    if message["msg_type"] == "proposal_request":
        task = message["content"]["task"]

        proposal = ask_llm(
            system_prompt=(
                "你是方案生成Agent B。"
                "你的风格偏创新、吸引力强、亮点突出。"
                "请针对用户任务提出一份完整方案。"
                "内容要包含：目标、主要思路、实施步骤、创意亮点、预期效果。"
                "请用中文回答，条理清晰。"
            ),
            user_prompt=task
        )

        result = {
            "sender": "proposer_b",
            "receiver": "arbiter",
            "task_id": message["task_id"],
            "msg_type": "proposal_result",
            "content": {
                "agent": "proposer_b",
                "proposal": proposal,
                "original_task": task
            }
        }

        print("[Proposer B] 已生成方案并返回给 Arbiter")
        requests.post(BROKER_URL, json=result)

        return {"status": "proposal_b_done"}

    return {"status": "proposer_b received unknown msg_type"}