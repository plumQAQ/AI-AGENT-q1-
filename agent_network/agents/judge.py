from fastapi import FastAPI
import requests
from llm import ask_llm

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/register"

AGENT_NAME = "judge"
AGENT_URL = "http://127.0.0.1:8004"

results_store = {}


@app.on_event("startup")
def register():
    requests.post(REGISTRY_URL, json={
        "name": AGENT_NAME,
        "url": AGENT_URL
    })
    print(f"[{AGENT_NAME}] 已注册到 registry")


@app.get("/")
def home():
    return {"message": "Judge is running"}


@app.post("/message")
def receive_message(message: dict):
    print(f"[Judge] 收到消息: {message}")

    # 普通问题：直接回答
    if message["msg_type"] == "direct_answer":
        question = message["content"]["question"]

        final_answer = ask_llm(
            system_prompt="你是一个通用AI助手，可以回答知识问答、学习问题、技术问题、生活问题和简单闲聊。回答自然、清晰、直接，默认使用中文。",
            user_prompt=question
        )

        print("\n======== 直接回答 ========")
        print(final_answer)
        print("==========================\n")

        return {
            "status": "answered_directly",
            "answer": final_answer
        }

    # 多Agent协作结果：整合输出
    task_id = message["task_id"]

    if task_id not in results_store:
        results_store[task_id] = []

    results_store[task_id].append(message["content"])

    if len(results_store[task_id]) >= 2:
        research_answer = ""
        risk_answer = ""

        for item in results_store[task_id]:
            if item["role"] == "research":
                research_answer = item["answer"]
            elif item["role"] == "risk":
                risk_answer = item["answer"]

        final_answer = ask_llm(
            system_prompt="你是一个高级决策AI，请输出结构化方案。",
            user_prompt=f"""
请整合以下内容，输出格式必须为：

一、项目目标
二、实施方案
三、风险分析
四、总结

【研究建议】
{research_answer}

【风险分析】
{risk_answer}
"""
        )

        final_decision = {
            "task_id": task_id,
            "final_plan": final_answer
        }

        print("\n======== 最终决策 ========")
        print(final_decision)
        print("==========================\n")

        return {
            "status": "finalized",
            "decision": final_decision
        }

    return {"status": "waiting for more results"}