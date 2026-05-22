from fastapi import FastAPI

app = FastAPI()

services = {}


@app.get("/")
def home():
    return {"message": "Registry is running"}


@app.post("/register")
def register(service: dict):
    name = service["name"]
    url = service["url"]
    services[name] = url
    return {
        "status": "registered",
        "services": services
    }


@app.get("/services")
def get_services():
    return services