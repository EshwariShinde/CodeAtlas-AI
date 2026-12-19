import chromadb
from sentence_transformers import SentenceTransformer


client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="codeatlas_knowledge"
)

model = SentenceTransformer("all-MiniLM-L6-v2")


def delete_repository_chunks(repository):

    collection.delete(
        where={"repository": repository}
    )

    return {
        "message": "Old repository chunks deleted",
        "repository": repository
    }


def store_code_chunks(chunks, file_path):

    if not chunks:
        return {"message": "No code chunks to store"}

    # Support both old string chunks and new metadata chunks
    documents = []
    chunk_metadata = []

    for index, chunk in enumerate(chunks):

        if isinstance(chunk, dict):

            documents.append(chunk["code"])

            chunk_metadata.append({
                "chunk_index": index,
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"]
            })

        else:

            documents.append(chunk)

            chunk_metadata.append({
                "chunk_index": index,
                "start_line": 0,
                "end_line": 0
            })

    # Generate embeddings
    embeddings = model.encode(documents).tolist()

    # Extract repository name
    parts = file_path.split("/", 2)

    if len(parts) >= 3:
        repository = f"{parts[0]}/{parts[1]}"
    else:
        repository = "unknown"

    # Generate unique IDs
    ids = [
        f"{file_path}_{i}"
        for i in range(len(documents))
    ]

    # Store metadata
    metadatas = []

    for metadata in chunk_metadata:

        metadatas.append({
            "file_path": file_path,
            "chunk_index": metadata["chunk_index"],
            "start_line": metadata["start_line"],
            "end_line": metadata["end_line"],
            "repository": repository
        })

    # Store everything in ChromaDB
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "message": "Code stored successfully",
        "repository": repository,
        "total_chunks": len(documents)
    }


def search_code(query, n_results=3, repository=None):

    query_embedding = model.encode([query]).tolist()

    query_parameters = {
        "query_embeddings": query_embedding,
        "n_results": n_results
    }

    if repository:
        query_parameters["where"] = {
            "repository": repository
        }

    results = collection.query(**query_parameters)

    return results