import os 
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.vector_store import build_vector_store, load_vector_store, get_retriever

def get_llm():
    rturn ChatMistralAI(
        model="mistral-small-latest",
        mistral_api_key=os.getenv("MISTRALAI_API_KEY"),
        temperature=0.3,
    )

def format_docs(docs):
    return "\n\n".join([f"Chunk {doc.metadata['chunk_index']}:\n{doc.page_content}" for doc in docs])

def build_rag_chain(transcript:str):

    vector_store = build_vector_store(transcript)

    retriever = get_retriever(vector_store, k = 4 )

    llm = get_llm

    prompt = ChatPromptTemplate.from_messages(
        [
        (
            "system":
            """you are an expert meeting assistent . Answer the user question only based only on the meeting trascript context provided below.messages=
            if answer in not found in the context , say:
                "i could not find the info in the  meeting transcript."
                 
                  always be consice and presice if quoting someone, mention it clearly.
                   context from meeting transcript:{context} """ ,

        ),
        ("human","{question}")
        ]
    )
    #2:37:58
