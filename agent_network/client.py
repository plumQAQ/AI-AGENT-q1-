import requests
import uuid

BROKER_URL = "http://127.0.0.1:9100/send"

task = input("请输入任务：")

message = {
    "sender": "user",
    "receiver": "arbiter",
    "task_id": str(uuid.uuid4()),
    "msg_type": "task",
    "content": {
        "task": task
    }
}

resp = requests.post(BROKER_URL, json=message)

print("Broker 返回结果：")
print(resp.json())