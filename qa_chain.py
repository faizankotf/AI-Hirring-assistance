from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama

from src.rag.prompt import PROMPT  # your existing prompt

from langchain_core.output_parsers import StrOutputParser
def get_chain():
    llm = ChatOllama(
        model="llama3.2:1b",
        temperature=0.2   # lower = more structured output
    )

    return PROMPT | llm | StrOutputParser()