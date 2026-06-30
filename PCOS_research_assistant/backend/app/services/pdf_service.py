import fitz


class PDFService:
    @staticmethod
    def extract_text(file_bytes: bytes) -> str:
        """
        Extract text from a PDF file.
        """
        document = fitz.open(stream=file_bytes, filetype="pdf")

        text = ""

        for page in document:
            text += page.get_text()

        document.close()

        return text.strip()