from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

load_dotenv(Path(__file__).with_name(".env"), override=True)

model = init_chat_model("claude-sonnet-5-5", model_provider="anthropic")


class Bill(BaseModel):
    """Details extracted from a bill payment message."""
    vendor: Optional[str] = Field(default=None, description="Company or utility being paid")
    bill_type: Optional[str] = Field(default=None, description="Kind of bill, e.g. electricity, phone")
    amount: Optional[float] = Field(default=None, description="Amount as a number, only if stated in the text")
    currency: Optional[str] = Field(default=None, description="Currency code, only if stated in the text")
    due_date: Optional[str] = Field(default=None, description="Due date in YYYY-MM-DD, only if clear")

    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, v):
        if isinstance(v, str) and v.strip().lower() in {"null", "none", "n/a", "unknown", ""}:
            return None
        return v


prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Extract bill details from the message. Only fill in fields that are "
     "explicitly stated. If a field is not mentioned, omit it. "
     "Dates are written DAY/MONTH/YEAR unless stated otherwise."),
    ("human", "{text}"),
])

pipeline = prompt | model.with_structured_output(Bill, method="json_schema")

texts = [
    "Please pay my PEC electricity bill on due date 12/08/2026",
    "Please pay my PEC electricity bill on due date 12/08/2026, amount is 100.00 dollars",
]

for t in texts:
    result = pipeline.invoke({"text": t})
    print(result.model_dump_json(indent=2))


bill_prompt = ChatPromptTemplate.from_messages([
    ("system", "Extract bill details. Only fill in fields that are explicitly stated. "
               "If a field is not mentioned, omit it. Dates are DAY/MONTH/YEAR."),
    ("human", "{text}"),
])


messages = [
    "Please pay my PEC electricity bill on due date 12/08/2026",
    "T-Mobile phone bill, 155 dollars, due 05/01/2027",
    "Reminder: water bill is due next week",
    "Pay Bright Tutors Rs 4,500 by 10/01/2027",
]

print("=== BATCH ===")
bill_pipeline = bill_prompt | model.with_structured_output(Bill, method="json_schema")

results = bill_pipeline.batch([{"text": t} for t in messages])
for msg, r in zip(messages, results):
    print(msg)
    print(r.model_dump_json(indent=2))

print("=== STREAMING ===")
for chunk in model.stream("Explain what a Pydantic model is in 3 sentences."):
    print(chunk.content,end="",flush=True)
    print()