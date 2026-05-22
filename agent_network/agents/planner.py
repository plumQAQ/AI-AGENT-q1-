from fastapi import FastAPI
import requests

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"
BROKER_URL = "http://127.0.0.1:9100/send"

AGENT_NAME = "planner"
AGENT_URL = "http://127.0.0.1:8001"


@app.on_event("startup")
def register():
    requests.post(REGISTRY_URL, json={
        "name": AGENT_NAME,
        "url": AGENT_URL
    })
    print(f"[{AGENT_NAME}] 已注册到 registry")


@app.get("/")
def home():
    return {"message": "Planner is running"}


def is_complex_task(text: str) -> bool:
    keywords = [
        "设计", "策划", "制定", "规划", "分析", "方案", "计划",
        "项目", "活动", "安排", "优化", "研究", "实现"
    ]
    return any(word in text for word in keywords)


@app.post("/message")
def receive_message(message: dict):
    print(f"[Planner] 收到消息: {message}")

    if message["msg_type"] == "task":
        task_id = message["task_id"]
        user_task = message["content"]["task"]

        # 复杂任务：走多Agent协作
        if is_complex_task(user_task):
            subtask1 = {
                "sender": "planner",
                "receiver": "researcher",
                "task_id": task_id,
                "msg_type": "subtask",
                "content": {
                    "question": user_task
                }
            }

            subtask2 = {
                "sender": "planner",
                "receiver": "risk",
                "task_id": task_id,
                "msg_type": "subtask",
                "content": {
                    "question": user_task
                }
            }

            print("[Planner] 判断为复杂任务，发送给 Researcher 和 Risk")
            requests.post(BROKER_URL, json=subtask1)
            requests.post(BROKER_URL, json=subtask2)

            return {"status": "planner dispatched subtasks"}

        # 普通问题：直接交给 Judge
        direct_task = {
            "sender": "planner",
            "receiver": "judge",
            "task_id": task_id,
            "msg_type": "direct_answer",
            "content": {
                "question": user_task
            }
        }

        print("[Planner] 判断为普通问题，直接发送给 Judge")
        requests.post(BROKER_URL, json=direct_task)
        return {"status": "planner sent direct question to judge"}

    return {"status": "planner received unknown msg_type"}