from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LCDocument

class TextProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 100):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
        )

    def process_text(self, text: str, metadata: dict = None) -> List[LCDocument]:
        """Split text into chunks and return LangChain documents."""
        chunks = self.splitter.split_text(text)
        documents = [
            LCDocument(page_content=chunk, metadata=metadata or {})
            for chunk in chunks
        ]
        return documents

processor = TextProcessor()
