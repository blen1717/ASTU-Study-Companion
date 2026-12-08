# ASTU Study Companion 🎓

**An AI-powered study assistant that helps ASTU students understand their lecture notes using Retrieval-Augmented Generation (RAG).**

## 📌 Project Overview

ASTU Study Companion is an intelligent chatbot designed to help students learn from their course materials. Students can ask questions about their lecture notes and receive AI-generated answers grounded in the uploaded learning materials.

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information before generating an answer.

## ✨ Features

- Ask questions about lecture notes using natural language.
- Retrieve relevant information from course materials.
- Generate contextual answers using Google Gemini.
- Display source documents used to generate answers.
- Chat through a simple Streamlit web interface.
- Generate embeddings locally using FastEmbed.

## 🛠️ Technologies Used

- **Python** – Main programming language
- **LlamaIndex** – RAG framework
- **FastEmbed** – Local text embeddings
- **Google Gemini** – AI response generation
- **Streamlit** – Web application interface
- **Vector Index** – Semantic search and document retrieval

## 🏗️ System Architecture

1. **Document Loading:** Reads lecture notes and learning materials.
2. **Text Chunking:** Divides documents into smaller text sections.
3. **Embedding Generation:** Converts text chunks into numerical vectors using FastEmbed.
4. **Vector Indexing:** Stores the embeddings for semantic retrieval.
5. **Retrieval:** Finds relevant lecture-note sections based on the student's question.
6. **Response Generation:** Gemini uses the retrieved context to generate an answer.
7. **User Interface:** Streamlit provides the interactive chatbot.

## 📂 Project Structure

```text
ASTU-Study-Companion/
│
├── app.py
├── chatbot.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   └── rag_pipeline.py
│
└── tests/
```

**Note:** Lecture materials, generated vector storage, virtual environments, and API credentials are kept locally and excluded from the GitHub repository.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/blen1717/ASTU-Study-Companion.git
cd ASTU-Study-Companion
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your Gemini API key

Create a `.env` file in the project root and add the Gemini API key using the environment variable name expected by the application.

**Never upload your `.env` file to GitHub.**

### 5. Add lecture materials

Create a `data` folder and place your supported lecture documents inside it.

### 6. Build the knowledge index

```bash
python src/rag_pipeline.py
```

### 7. Launch the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🎯 Project Goal

The goal of ASTU Study Companion is to make learning more accessible by helping students interact with their lecture materials through an AI-powered question-answering system.

## 👩‍💻 Developer

**Blen Assefa**

Computer Science and Engineering Student  
Adama Science and Technology University (ASTU)

GitHub: [@blen1717](https://github.com/blen1717)

---

*Built as an AI and Machine Learning project.*
