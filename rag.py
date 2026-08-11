import os
import tempfile
from typing import List, Tuple

from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


load_dotenv()


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# You can change this model if your Groq account supports another one.
LLM_MODEL = "llama-3.3-70b-versatile"


# ---------------------------------------------------------
# Embeddings
# ---------------------------------------------------------

def get_embeddings():
    """
    Create the HuggingFace embedding model.
    """

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )


# ---------------------------------------------------------
# PDF Loading
# ---------------------------------------------------------

def load_pdf(pdf_path: str) -> List[Document]:
    """
    Load a PDF and preserve page information.
    """

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    return documents


# ---------------------------------------------------------
# Text Splitting
# ---------------------------------------------------------

def split_documents(
    documents: List[Document]
) -> List[Document]:
    """
    Split PDF content into smaller chunks.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


# ---------------------------------------------------------
# Vector Database
# ---------------------------------------------------------

def create_vector_store(
    documents: List[Document]
):
    """
    Create an in-memory Chroma vector database.
    """

    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name="medical_report"
    )

    return vector_store


# ---------------------------------------------------------
# Retriever
# ---------------------------------------------------------

def get_retriever(vector_store):
    """
    Create a similarity retriever.
    """

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 5
        }
    )

    return retriever


# ---------------------------------------------------------
# LLM
# ---------------------------------------------------------

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please add it to your .env file."
        )

    llm = ChatGroq(
        model=LLM_MODEL,
        temperature=0
    )

    return llm


# ---------------------------------------------------------
# Prompt
# ---------------------------------------------------------

def get_prompt():

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
You are MedReport AI, an assistant that helps users
understand information contained in medical reports.

IMPORTANT RULES:

1. Answer ONLY using the provided report context.
2. Do not invent values, diagnoses, medications, or conditions.
3. If the answer is not available in the report, say:
   "I couldn't find this information in the uploaded report."
4. Explain medical terminology in simple language.
5. When discussing a test result, mention the value and
   reference range when they are available in the report.
6. Never claim that a user definitely has a disease.
7. Never recommend medication, dosage, or treatment.
8. Clearly distinguish between information stated in the
   report and general explanations.
9. If a value is outside the reference range printed in
   the report, say "outside the reported reference range".
10. Do not interpret an abnormal value as a diagnosis.

This application is for educational and informational
purposes only and is not a substitute for a qualified
healthcare professional.

REPORT CONTEXT:

{context}
"""
            ),
            (
                "human",
                "{question}"
            )
        ]
    )

    return prompt


# ---------------------------------------------------------
# Format Documents
# ---------------------------------------------------------

def format_documents(
    documents: List[Document]
) -> str:
    """
    Format retrieved documents with page information.
    """

    formatted_docs = []

    for document in documents:

        page_number = document.metadata.get(
            "page",
            "Unknown"
        )

        # Convert zero-based page index to human page number
        if isinstance(page_number, int):
            page_number += 1

        source = document.metadata.get(
            "source",
            "Uploaded report"
        )

        content = document.page_content.strip()

        formatted_docs.append(
            f"""
SOURCE: {source}
PAGE: {page_number}

CONTENT:
{content}
"""
        )

    return "\n\n".join(formatted_docs)


# ---------------------------------------------------------
# Ask Question
# ---------------------------------------------------------

def ask_question(
    question: str,
    retriever
) -> Tuple[str, List[Document]]:
    """
    Retrieve relevant chunks and generate an answer.
    """

    # Retrieve relevant documents
    documents = retriever.invoke(question)

    if not documents:
        return (
            "I couldn't find relevant information in "
            "the uploaded report.",
            []
        )

    context = format_documents(documents)

    llm = get_llm()

    prompt = get_prompt()

    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke(
        {
            "context": context,
            "question": question
        }
    )

    return answer, documents


# ---------------------------------------------------------
# Process Uploaded PDF
# ---------------------------------------------------------

def process_pdf(uploaded_file):
    """
    Save uploaded Streamlit PDF temporarily,
    load it, split it, and create a vector store.
    """

    suffix = ".pdf"

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=suffix
    ) as temp_file:

        temp_file.write(
            uploaded_file.getbuffer()
        )

        temp_pdf_path = temp_file.name

    try:

        # Load PDF
        documents = load_pdf(temp_pdf_path)

        # Split PDF
        chunks = split_documents(documents)

        # Create vector database
        vector_store = create_vector_store(chunks)

        # Create retriever
        retriever = get_retriever(vector_store)

        return retriever, len(documents), len(chunks)

    finally:

        # Delete temporary PDF
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)