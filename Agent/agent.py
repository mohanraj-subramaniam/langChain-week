from pathlib  import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv(Path(__file__).parent / ".env")

#model = init_chat_model("claude-sonnet-5-5",model_provider="anthropic")