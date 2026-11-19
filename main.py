
import os
from dotenv import load_dotenv
from openai import OpenAI

# 读取 .env 文件
load_dotenv()

# 获取 DeepSeek API Key
api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise ValueError("没有找到 DeepSeek API Key，请检查 .env 文件")

# 创建模型客户端
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# 向 DeepSeek 发送问题
response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[
        {"role": "system", "content": "你是一个专业的 AI 助手。"},
        {"role": "user", "content": "请用简单的语言解释什么是 AI Agent。"}
    ]
)

# 输出模型回答
print(response.choices[0].message.content)
