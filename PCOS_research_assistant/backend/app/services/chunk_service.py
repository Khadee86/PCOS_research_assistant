class ChunkService:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[dict]:
        """
        Split long paper text into overlapping chunks.
        """

        chunks = []
        start = 0
        chunk_id = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": chunk_id,
                    "text": chunk_text,
                    "start_char": start,
                    "end_char": end
                })

            chunk_id += 1
            start += chunk_size - overlap

        return chunks