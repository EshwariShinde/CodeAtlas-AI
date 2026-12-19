from backend.vector_store import search_code
from backend.llm import ask_gemini


def answer_repository_question(question, repository):

    try:
        # Step 1: Search only inside the selected repository
        results = search_code(
            question,
            n_results=5,
            repository=repository
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not documents:
            return {
                "question": question,
                "repository": repository,
                "answer": (
                    "No relevant code was found in this repository. "
                    "Try re-ingesting the repository or asking another question."
                ),
                "sources": [],
                "code_snippets": []
            }

        # Step 2: Prepare context and source references
        context = ""
        sources = []
        code_snippets = []

        for index, document in enumerate(documents):

            metadata = metadatas[index] if index < len(metadatas) else {}

            file_path = metadata.get("file_path", "Unknown file")
            chunk_index = metadata.get("chunk_index", "Unknown")
            start_line = metadata.get("start_line", 0)
            end_line = metadata.get("end_line", 0)

            # Format line references
            if start_line and end_line:
                line_reference = f"Lines {start_line}-{end_line}"
            else:
                line_reference = "Line numbers unavailable"

            # Add retrieved code and its location to Gemini context
            context += f"""
File: {file_path}
Chunk: {chunk_index}
Source location: {line_reference}

Code:
{document}

-------------------------
"""

            # Avoid duplicate source file entries
            if file_path not in sources:
                sources.append(file_path)

            # Store code and metadata for frontend display
            code_snippets.append({
                "file_path": file_path,
                "chunk_index": chunk_index,
                "start_line": start_line,
                "end_line": end_line,
                "code": document
            })

        # Step 3: Create an improved prompt for Gemini
        prompt = f"""
You are CodeAtlas AI, an intelligent GitHub repository assistant.

Selected repository: {repository}

Answer the user's question using ONLY the retrieved
repository code provided below.

STRICT RULES:

1. Base every technical claim on the provided code.
2. Never invent functions, classes, files, or implementations.
3. Mention relevant source file paths.
4. Include exact line-number references when available.
5. Never guess or fabricate line numbers.
6. Explain technical concepts in simple language.
7. If evidence is incomplete, clearly mention the limitation.
8. Distinguish confirmed implementation details from interpretations.
9. If retrieved code cannot answer the question,
   explain what additional context is needed.

RETRIEVED REPOSITORY CODE:

{context}

USER QUESTION:

{question}

RESPONSE FORMAT:

1. Direct Answer
2. How It Works
3. Relevant Files (include line numbers)
4. Important Observations

Keep the answer clear, structured, and technically accurate.
"""

        # Step 4: Generate answer using Gemini
        answer = ask_gemini(prompt)

        # Step 5: Return answer with source references
        return {
            "question": question,
            "repository": repository,
            "answer": answer,
            "sources": sources,
            "code_snippets": code_snippets
        }

    except Exception as e:

        return {
            "question": question,
            "repository": repository,
            "answer": (
                f"An error occurred while analyzing the repository: {str(e)}"
            ),
            "sources": [],
            "code_snippets": []
        }