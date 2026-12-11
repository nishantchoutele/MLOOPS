#ACTIONABLE_ITEMS, decisions , questions 


from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables import RunnablePassthrough
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnable import RunnableParser, Runnablepassthrough, runnable_lambda
import os

def get_llm():
    """Initialize the Mistral language model."""

    api_key = os.getenv("MISTRALAI_API_KEY")
    if not api_key:
            raise ValueError("MISTRALAI_API_KEY is missing from your .env file.")
    return ChatMistralAI(
            model="mistral-small-latest",
            mistral_api_key=api_key,
            temperature=0.2,
            max_tokens=512
        )

def_build_chain(system_prompt: str):
    """Build a chain for summarization using the provided system prompt."""

    llm = get_llm()
    return (RunnablePassthrough() | runnable_lambda(lambda x: {"txt": x}) | RunnableParser(StrOutputParser())) | llm

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{txt}")
    ])

    return prompt | llm | StrOutputParser()