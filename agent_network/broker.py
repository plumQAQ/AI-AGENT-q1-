from fastapi import FastAPI
import requests

app = FastAPI()

REGISTRY_URL = "http://127.0.0.1:9000/services"


@app.get("/")
def home():
    return {"message": "Broker is running"}


@app.post("/send")
def send_message(message: dict):
    services = requests.get(REGISTRY_URL).json()
    receiver = message["receiver"]

    if receiver not in services:
        return {
            "status": "error",
            "reason": f"receiver '{receiver}' not found"
        }

    target_url = services[receiver] + "/message"

    try:
        resp = requests.post(target_url, json=message)
        return {
            "status": "sent",
            "to": receiver,
            "target_url": target_url,
            "response": resp.json()
        }
    except Exception as e:
        return {
            "status": "error",
            "reason": str(e)
        }