# 🚀 CodeAtlas AI

### Your AI-Powered GitHub Repository Intelligence Assistant

CodeAtlas AI is an intelligent code analysis assistant that helps developers understand, explore, and interact with GitHub repositories using Artificial Intelligence and Retrieval-Augmented Generation (RAG).

Instead of manually navigating hundreds of source files, developers can connect a public GitHub repository and ask questions about its architecture, implementation, functions, and code behaviour using natural language.

---

## ✨ Key Features

- **GitHub Repository Integration:** Connect public GitHub repositories using their URLs.
- **Automated Code Ingestion:** Fetch and process source files automatically.
- **Intelligent Code Chunking:** Divide source code into meaningful chunks while preserving line-number metadata.
- **Semantic Code Search:** Find relevant code using vector embeddings.
- **AI-Powered Q&A:** Ask natural-language questions about repository implementation.
- **Repository-Specific RAG:** Retrieve relevant context from the selected repository before generating answers.
- **Source Code References:** Display relevant file paths and line ranges.
- **Syntax Highlighting:** Display code snippets with readable formatting.
- **Copy Code:** Copy retrieved code snippets directly.
- **Error Handling:** Handle repository retrieval and AI-generation errors.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Build Tool | Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Repository Integration | GitHub REST API |
| RAG Implementation | Retrieval-Augmented Generation |

---

## 🏗️ System Architecture

CodeAtlas AI follows a Retrieval-Augmented Generation architecture.

### Workflow

1. User enters a public GitHub repository URL.
2. Backend retrieves repository information and source files.
3. Supported source files are filtered and processed.
4. Code is divided into chunks with file and line-number metadata.
5. Sentence Transformers generates vector embeddings.
6. ChromaDB stores the code chunks and their metadata.
7. User submits a natural-language question.
8. Semantic search retrieves relevant code from the selected repository.
9. Retrieved code is passed to Google Gemini as context.
10. Gemini generates an answer based on the retrieved repository information.
11. Frontend displays the answer, source files, and retrieved code snippets.

---

## 📂 Project Structure

```text
CodeAtlas-AI/
│
├── backend/
│   ├── main.py
│   ├── github_reader.py
│   ├── code_processor.py
│   ├── vector_store.py
│   ├── repo_ingestion.py
│   ├── llm.py
│   └── qa_engine.py
│
├── frontend/
│   ├── src/
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
│
├── chroma_db/
├── .env
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.11 or later
- Node.js and npm
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CodeAtlas-AI
```

### 2. Set up the backend

Create and activate a virtual environment:

```bash
python -m venv venv
```

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required Python packages:

```bash
pip install fastapi uvicorn python-dotenv requests google-genai chromadb sentence-transformers
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your actual API key.

**Never upload your API key to GitHub.**

### 4. Start the backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Start the development server:

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## 💡 Example Questions

After connecting a repository, users can ask questions such as:

- What does this repository do?
- Explain how authentication works.
- Which files handle login functionality?
- Explain the URL-safe serialization process.
- Identify important functions and classes.
- Explain how a particular module works.
- Are there any potential issues in the retrieved code?

---

## 🔍 Core Concepts

### Retrieval-Augmented Generation (RAG)

RAG combines semantic retrieval with language generation.

Rather than relying only on the AI model's existing knowledge, CodeAtlas AI retrieves relevant source code from the connected repository and provides it as context for answering questions.

### Vector Embeddings

Sentence Transformers converts code chunks into numerical representations called embeddings.

These embeddings allow CodeAtlas AI to identify semantically relevant code based on the user's question.

### ChromaDB

ChromaDB stores code embeddings alongside metadata such as:

- Repository name
- File path
- Chunk index
- Starting line
- Ending line

This metadata helps connect generated explanations to their source code.

---

## ⚠️ Current Limitations

- Currently supports public GitHub repositories.
- Processes selected common programming and web-development file extensions.
- Repository ingestion is limited to the first 100 files returned by the current implementation.
- Files larger than 200 KB are skipped.
- AI answers depend on the relevance and completeness of retrieved code.
- Line ranges identify retrieved code chunks and should not be treated as guaranteed exact locations for every individual AI-generated claim.

---

## 🔮 Future Enhancements

- Repository architecture visualization.
- Automated bug detection.
- AI-powered documentation generation.
- Advanced code dependency analysis.
- Multi-agent repository analysis workflows.
- Repository comparison.
- Deployment as a publicly accessible web application.

---

## 👩‍💻 Project

**CodeAtlas AI**

An AI-powered approach to understanding and exploring code repositories.

Built using React, FastAPI, Gemini, ChromaDB, and Retrieval-Augmented Generation.