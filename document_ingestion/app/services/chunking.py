from collections.abc import Sequence

SEPARATORS: Sequence[str] = ("\n\n", "\n", ". ", " ", "")

def recursive_chunk(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Character-based recursive splitting, with bounded overlap."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be smaller than chunk_size")
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            floor = start + max(1, chunk_size // 2)
            cut = max((text.rfind(sep, floor, end) for sep in SEPARATORS[:-1]), default=-1)
            if cut > start:
                end = cut + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks

def token_chunk(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Token-window splitting using tiktoken's cl100k_base encoding."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be smaller than chunk_size")
    import tiktoken
    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)
    chunks: list[str] = []
    step = chunk_size - overlap
    for start in range(0, len(tokens), step):
        part = encoding.decode(tokens[start:start + chunk_size]).strip()
        if part:
            chunks.append(part)
        if start + chunk_size >= len(tokens):
            break
    return chunks

def split_text(text: str, strategy: str, chunk_size: int, overlap: int) -> list[str]:
    if strategy == "recursive":
        return recursive_chunk(text, chunk_size, overlap)
    if strategy == "token":
        return token_chunk(text, chunk_size, overlap)
    raise ValueError("strategy must be 'recursive' or 'token'")
