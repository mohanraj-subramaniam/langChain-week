from pathlib import Path
from typing import Optional
from dotenv import load_dotenv,find_dotenv,dotenv_values
from pydantic import BaseModel, Field, field_validator
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
import os


load_dotenv(Path(__file__).with_name(".env"))
#path = Path(__file__).with_name(".env")

#for key, value in dotenv_values(path).items():
# print(key,value)

# 1. Read a file or site
# 2. Get the Job Description
# 3. Read through a skill
#