from backend.github_reader import (
    get_repository_files,
    get_file_content
)

from backend.code_processor import split_code_into_chunks_with_metadata

from backend.vector_store import (
    store_code_chunks,
    delete_repository_chunks
)


# Supported programming languages
SUPPORTED_EXTENSIONS = (
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".cpp", ".c", ".html", ".css"
)


def ingest_repository(owner, repo):

    repository_name = f"{owner}/{repo}"

    print(f"Starting ingestion: {repository_name}")

    # Step 1: Fetch repository files
    repository_data = get_repository_files(owner, repo)

    if "error" in repository_data:
        return repository_data

    files = repository_data["files"]

    # Step 2: Delete previously stored repository chunks
    print(f"Removing old vectors for: {repository_name}")

    delete_repository_chunks(repository_name)

    total_files_processed = 0
    total_chunks_stored = 0
    failed_files = []

    # Step 3: Process supported source files
    for file in files:

        file_path = file["path"]

        if not file_path.lower().endswith(SUPPORTED_EXTENSIONS):
            continue

        # Skip files larger than 200 KB
        if file.get("size", 0) > 200000:
            continue

        print(f"Processing: {file_path}")

        # Step 4: Fetch source code
        file_data = get_file_content(owner, repo, file_path)

        if "error" in file_data:
            failed_files.append(file_path)
            continue

        code = file_data["content"]

        if not code.strip():
            continue

        # Step 5: Split code and capture line-number metadata
        chunks = split_code_into_chunks_with_metadata(code)

        # Step 6: Store code and line metadata in ChromaDB
        result = store_code_chunks(
            chunks,
            f"{repository_name}/{file_path}"
        )

        total_files_processed += 1
        total_chunks_stored += result.get("total_chunks", 0)

    print(f"Completed ingestion: {repository_name}")

    return {
        "repository": repository_name,
        "files_processed": total_files_processed,
        "total_chunks_stored": total_chunks_stored,
        "failed_files": failed_files,
        "message": "Repository ingestion completed"
    }