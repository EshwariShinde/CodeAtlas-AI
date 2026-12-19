def split_code_into_chunks_with_metadata(code, chunk_size=1000, overlap=200):

    # Validate inputs
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    if not code:
        return []

    lines = code.splitlines(keepends=True)

    # Identify top-level function and class declarations
    block_starts = []

    for i, line in enumerate(lines):

        stripped = line.strip()

        if not stripped:
            continue

        is_top_level = line == line.lstrip()

        is_declaration = stripped.startswith((
            "def ",
            "class ",
            "async def ",
            "function ",
            "export function ",
            "export class ",
            "public class ",
            "private class "
        ))

        if is_top_level and is_declaration:
            block_starts.append(i)

    # If no declarations exist, keep entire code together
    if not block_starts:
        if code.strip():
            return [{
                "code": "".join(lines),
                "start_line": 1,
                "end_line": len(lines)
            }]
        return []

    # Include imports and other code before first declaration
    if block_starts[0] > 0:
        block_starts.insert(0, 0)

    # Divide code into complete blocks
    blocks = []

    for i in range(len(block_starts)):

        start = block_starts[i]

        if i + 1 < len(block_starts):
            end = block_starts[i + 1]
        else:
            end = len(lines)

        block = "".join(lines[start:end])

        if block.strip():
            blocks.append({
                "code": block,
                "start_line": start + 1,
                "end_line": end
            })

    # Combine blocks and maintain overlap
    chunks = []
    current_blocks = []
    current_length = 0

    for block in blocks:

        block_length = len(block["code"])

        if current_blocks and current_length + block_length > chunk_size:

            # Save current chunk
            chunks.append({
                "code": "".join(
                    item["code"] for item in current_blocks
                ),
                "start_line": current_blocks[0]["start_line"],
                "end_line": current_blocks[-1]["end_line"]
            })

            # Carry previous complete blocks into next chunk
            overlap_blocks = []
            overlap_length = 0

            for previous_block in reversed(current_blocks):

                previous_length = len(previous_block["code"])

                if overlap_length + previous_length > overlap:
                    break

                overlap_blocks.insert(0, previous_block)
                overlap_length += previous_length

            current_blocks = overlap_blocks
            current_length = overlap_length

        current_blocks.append(block)
        current_length += block_length

    # Save final chunk
    if current_blocks:

        chunks.append({
            "code": "".join(
                item["code"] for item in current_blocks
            ),
            "start_line": current_blocks[0]["start_line"],
            "end_line": current_blocks[-1]["end_line"]
        })

    return chunks


# Preserve the original function for existing code
def split_code_into_chunks(code, chunk_size=1000, overlap=200):

    chunks = split_code_into_chunks_with_metadata(
        code,
        chunk_size,
        overlap
    )

    return [chunk["code"] for chunk in chunks]


# Test the chunking algorithm
if __name__ == "__main__":

    code = """
def login():
    username = input()
    password = input()
    return username, password

def logout():
    print("Logged out")

class User:
    def profile(self):
        return "User profile"
"""

    chunks = split_code_into_chunks_with_metadata(
        code,
        chunk_size=1000,
        overlap=200
    )

    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks):

        print(f"\n--- CHUNK {i+1} ---")
        print("Start line:", chunk["start_line"])
        print("End line:", chunk["end_line"])
        print(chunk["code"]) 
        