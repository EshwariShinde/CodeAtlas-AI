from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.github_reader import (
    get_repository_details,
    get_repository_files,
    get_file_content
)
from urllib.parse import urlparse
from backend.qa_engine import answer_repository_question
from backend.repo_ingestion import ingest_repository


app = FastAPI(title="CodeAtlas AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeAtlas AI!",
        "status": "Running successfully"
    }


@app.get("/repository")
def get_repository(url: str):

    parsed_url = urlparse(url)

    if parsed_url.hostname not in ["github.com", "www.github.com"]:
        return {"error": "Please enter a valid GitHub URL"}

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        return {"error": "Invalid repository URL"}

    owner = parts[0]
    repo = parts[1]

    return get_repository_details(owner, repo)


@app.get("/repository/files")
def repository_files(url: str):

    parsed_url = urlparse(url)

    if parsed_url.hostname not in ["github.com", "www.github.com"]:
        return {"error": "Invalid GitHub URL"}

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        return {"error": "Invalid repository URL"}

    owner = parts[0]
    repo = parts[1]

    return get_repository_files(owner, repo)


@app.get("/repository/file")
def read_repository_file(url: str, path: str):

    parsed_url = urlparse(url)

    if parsed_url.hostname not in ["github.com", "www.github.com"]:
        return {"error": "Invalid GitHub URL"}

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        return {"error": "Invalid repository URL"}

    if not path or path.startswith("/"):
        return {"error": "Invalid file path"}

    owner = parts[0]
    repo = parts[1]

    return get_file_content(owner, repo, path)


# --------------------------------------------------
# ASK QUESTIONS ABOUT A SPECIFIC REPOSITORY
# --------------------------------------------------

@app.get("/ask")
def ask_repository(question: str, repository: str):

    parts = repository.split("/")

    if len(parts) != 2 or not all(parts):
        return {
            "error": "Invalid repository format. Use owner/repository."
        }

    result = answer_repository_question(
        question,
        repository
    )

    return result


# --------------------------------------------------
# INGEST GITHUB REPOSITORY
# --------------------------------------------------

@app.post("/repository/ingest")
def ingest_github_repository(url: str):

    parsed_url = urlparse(url)

    if parsed_url.hostname not in ["github.com", "www.github.com"]:
        return {"error": "Please enter a valid GitHub URL"}

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        return {"error": "Invalid repository URL"}

    owner, repo = parts

    return ingest_repository(owner, repo)
