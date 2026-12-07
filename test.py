from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

import os
key = os.getenv("ANTHROPIC_API_KEY")
print("API key:", key[:10] + "..." if key else None)
print("Auth token set:", bool(os.getenv("ANTHROPIC_AUTH_TOKEN")))


model = init_chat_model("claude-sonnet-5-5", model_provider="anthropic")
print(model.invoke("Say hello in one sentence.").content)

