from llm import ask_llm

result = ask_llm(
    system_prompt="你是一个简洁清晰的中文助手。",
    user_prompt="请用三句话介绍什么是计算机网络。"
)

print("模型返回内容：")
print(result)