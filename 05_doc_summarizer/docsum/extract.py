"""Turn free text into tidy data that a program can use."""
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


class Task(BaseModel):
    who: str = Field(description="person responsible")
    what: str = Field(description="what they will do")
    due: str = Field(description="date it is due, or empty")


class Minutes(BaseModel):
    """Facts pulled out of meeting minutes."""
    date: str
    present: list[str]
    tasks: list[Task]
    money_left: int = Field(description="dollars the team has left")


PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Extract the requested facts from the text. Do not invent anything."),
    ("human", "<text>\n{text}\n</text>"),
])


def extract(doc, llm, shape=Minutes):
    return (PROMPT | llm.with_structured_output(shape)).invoke({"text": doc.text})
