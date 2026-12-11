
import os

from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()


def get_llm():
    """Initialize the Mistral language model."""

    api_key = os.getenv("MISTRALAI_API_KEY")

    if not api_key:
        raise ValueError("MISTRALAI_API_KEY is missing from your .env file.")

    return ChatMistralAI(
        model="mistral-small-latest",
        mistral_api_key=api_key,
        temperature=0.3,
        max_tokens=512
    )


def split_transcript(transcript: str) -> list:
    """Split transcript into overlapping text chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    return splitter.split_text(transcript)


def summarize(transcript: str) -> str:
    """Summarize transcript using a map-reduce approach."""

    llm = get_llm()

    # MAP: Summarize each individual chunk
    map_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Summarize the following transcript chunk. "
            "Highlight key points, important information, and decisions. "
            "Keep the summary concise and clear."
        ),
        ("human", "{txt}")
    ])

    map_chain = map_prompt | llm | StrOutputParser()

    chunks = split_transcript(transcript)

    if not chunks:
        return ""

    chunk_summaries = [
        map_chain.invoke({"txt": chunk})
        for chunk in chunks
    ]

    combined = "\n\n".join(chunk_summaries)

    # REDUCE: Combine partial summaries
    combine_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a professional transcript summarizer. "
            "Combine the partial summaries into one coherent final summary. "
            "Use clear bullet points and preserve important details. "
            "Do not invent information."
        ),
        ("human", "{txt}")
    ])

    combine_chain = combine_prompt | llm | StrOutputParser()

    return combine_chain.invoke({"txt": combined})


def generate_title(summary: str) -> str:
    """Generate a concise title from the final summary."""

    llm = get_llm()

    title_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Generate a concise, professional title for this summary. "
            "Maximum 8 words. Return only the title."
        ),
        ("human", "{txt}")
    ])

    title_chain = title_prompt | llm | StrOutputParser()

    return title_chain.invoke({"txt": summary[:2000]})


if __name__ == "__main__":
    transcript_path = "transcripts/whisper_test_transcript.txt"

    with open(transcript_path, "r", encoding="utf-8") as file:
        transcript = file.read()

    print("Generating summary...")

    final_summary = summarize(transcript)

    print("\nFINAL SUMMARY")
    print("=" * 60)
    print(final_summary)

    title = generate_title(final_summary)

    print("\nGENERATED TITLE")
    print("=" * 60)
    print(title)
