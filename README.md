# 🏥 MedReport AI

MedReport AI is a GenAI-powered medical report understanding assistant built using Retrieval-Augmented Generation (RAG).

It allows users to upload a medical report in PDF format and ask questions about the information contained in the report. The application retrieves relevant sections from the uploaded document and uses an LLM to generate grounded responses.

## ✨ Features

- 📄 Upload medical reports in PDF format
- 🔍 RAG-based question answering
- 🤖 LLM-powered responses using Groq
- 🧠 HuggingFace sentence embeddings
- 🗄️ ChromaDB vector store
- 📚 Source and page references for answers
- 📊 Report information including page and chunk count
- 💡 Suggested questions
- 💬 Interactive Streamlit chat interface
- 🌙 Light and dark mode support
- 🗑️ Remove and upload another report

## 🧠 How It Works

```text
Medical Report PDF
        ↓
    PDF Loading
        ↓
   Text Extraction
        ↓
   Text Chunking
        ↓
HuggingFace Embeddings
        ↓
     ChromaDB
        ↓
  Similarity Retrieval
        ↓
   Relevant Context
        ↓
     Groq LLM
        ↓
   Generated Answer
        ↓
    Streamlit UI
```

## 🛠️ Tech Stack

- Python
- LangChain
- Groq
- Llama
- ChromaDB
- HuggingFace Sentence Transformers
- PyPDF
- Streamlit

## 📁 Project Structure

```text
MedReport-AI/
│
├── app.py
├── rag.py
├── requirements.txt
├── .env
├── README.md
│
└── sample_medical_report.pdf
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/MedReport-AI.git
cd MedReport-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

#### Windows

```powershell
.venv\Scripts\activate
```

#### Linux / macOS

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## 🔑 API Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace `your_groq_api_key` with your actual Groq API key.

## ▶️ Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## 💬 Example Questions

After uploading a report, you can ask questions such as:

```text
What is the hemoglobin value?
```

```text
What is the creatinine value?
```

```text
What is the reference range for creatinine?
```

```text
Which values are outside the reported reference range?
```

```text
What are the important test results?
```

```text
Summarize this report.
```

```text
What tests are included in this report?
```

## 📚 RAG Implementation

MedReport AI uses a Retrieval-Augmented Generation pipeline.

### 1. Document Loading

PDF documents are loaded using `PyPDFLoader`.

### 2. Text Splitting

The extracted text is divided into smaller chunks using `RecursiveCharacterTextSplitter`.

### 3. Embeddings

Text chunks are converted into vector representations using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

### 4. Vector Database

The generated embeddings are stored in ChromaDB.

### 5. Retrieval

When the user asks a question, the application retrieves the most relevant document chunks using similarity search.

### 6. Generation

The retrieved context is passed to the Groq-hosted Llama model to generate the final response.

## 🎯 Project Highlights

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation (RAG)
- Semantic search
- Vector databases
- PDF document processing
- LLM integration
- Prompt engineering
- LangChain
- Text embeddings
- Streamlit application development

## 🚀 Future Improvements

- 📊 Automatic extraction of test values into structured tables
- 🔄 Compare multiple medical reports
- 📈 Track test values across different reports
- 📑 Support multiple PDFs simultaneously
- 🖼️ OCR support for scanned reports
- 🔎 Hybrid search
- 🧾 Structured report summarization
- 💾 Persistent ChromaDB storage
- 🔐 User authentication
- ☁️ Cloud deployment

---

⭐ If you find this project useful, consider giving the repository a star.