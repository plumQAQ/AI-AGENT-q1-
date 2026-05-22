from fastapi import FastAPI
import requests
from llm import ask_llm

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"
BROKER_URL = "http://127.0.0.1:9100/send"

AGENT_NAME = "arbiter"
AGENT_URL = "http://127.0.0.1:8001"

proposal_store = {}
task_store = {}


@app.on_event("startup")
def register():
    requests.post(REGISTRY_URL, json={
        "name": AGENT_NAME,
        "url": AGENT_URL
    })
    print(f"[{AGENT_NAME}] 已注册到 registry")


@app.get("/")
def home():
    return {"message": "Arbiter is running"}


@app.post("/message")
def receive_message(message: dict):
    print(f"[Arbiter] 收到消息: {message}")

    # 用户任务进入仲裁Agent
    if message["msg_type"] == "task":
        task_id = message["task_id"]
        user_task = message["content"]["task"]

        task_store[task_id] = user_task

        msg_to_b = {
            "sender": "arbiter",
            "receiver": "proposer_b",
            "task_id": task_id,
            "msg_type": "proposal_request",
            "content": {
                "task": user_task
            }
        }

        msg_to_c = {
            "sender": "arbiter",
            "receiver": "proposer_c",
            "task_id": task_id,
            "msg_type": "proposal_request",
            "content": {
                "task": user_task
            }
        }

        print("[Arbiter] 已将任务发送给 proposer_b 和 proposer_c")
        requests.post(BROKER_URL, json=msg_to_b)
        requests.post(BROKER_URL, json=msg_to_c)

        return {"status": "arbiter dispatched task to B and C"}

    # 收到B/C方案
    if message["msg_type"] == "proposal_result":
        task_id = message["task_id"]

        if task_id not in proposal_store:
            proposal_store[task_id] = []

        proposal_store[task_id].append(message["content"])

        print(f"[Arbiter] 当前已收到 {len(proposal_store[task_id])} 份方案")

        if len(proposal_store[task_id]) >= 2:
            proposal_b = ""
            proposal_c = ""

            for item in proposal_store[task_id]:
                if item["agent"] == "proposer_b":
                    proposal_b = item["proposal"]
                elif item["agent"] == "proposer_c":
                    proposal_c = item["proposal"]

            original_task = task_store.get(task_id, "未找到原任务")

            final_answer = ask_llm(
                system_prompt=(
                    "你是一个仲裁型AI Agent。"
                    "你负责比较两个方案，并选择更优方案。"
                    "评判标准包括：完整性、可执行性、创新性、清晰度。"
                    "请明确说明你选择的是方案B还是方案C，并给出理由。"
                    "然后给出最终采用的方案总结。"
                ),
                user_prompt=f"""
用户任务：
{original_task}

下面是两个方案：

【方案B】
{proposal_b}

【方案C】
{proposal_c}

请按以下格式输出：

一、选择结果
二、选择理由
三、最终采用方案
"""
            )

            print("\n======== 仲裁结果 ========")
            print(final_answer)
            print("==========================\n")

            return {
                "status": "arbitration_complete",
                "result": final_answer
            }

        return {"status": "waiting_for_more_proposals"}

    return {"status": "arbiter received unknown msg_type"}