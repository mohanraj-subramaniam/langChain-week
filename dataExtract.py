from pathlib import Path;
from typing import Optional
from dotenv import load_dotenv;
from pydantic import BaseModel,Field;
from langchain.chat_models import init_chat_model;

load_dotenv(Path(__file__).with_name(".env"));

model = init_chat_model("claude-sonnet-5-5",model_provider="anthropic");

class Invoice(BaseModel):
    vendor: str=Field(description="Company or Vendor name")
    amount: float=Field(description="Total amount as a Number")
    currency: str=Field(description="Currency code")
    due_date: Optional[str]=Field(description="Date of due date")

extractor =model.with_structured_output(Invoice);

#text = """Hey, I have upcoming payment on T-mobile on 5th of the Month, for 155.00 dollars
# reminde me before 3 days"""

text = """Please pay my PEC electricity bill on due date 12/08/2026 amount is 100.00 dollars """

result = extractor.invoke(text);
print(result);
print(result.amount);
print(result.currency);
print(result.due_date);


