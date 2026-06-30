import json
import ollama


class LLMMetadataService:

    @staticmethod
    def extract_metadata(text: str) -> dict:
        """
        Extract structured metadata from a research paper using an LLM.
        """

        prompt = f"""
You are extracting metadata from an academic research paper.

Return ONLY valid JSON.

The JSON must contain:

{{
    "title": "",
    "authors": [],
    "journal": "",
    "year": "",
    "doi": "",
    "keywords": [],
    "abstract": ""
}}

Paper:

{text[:8000]}
"""

        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return json.loads(response["message"]["content"])