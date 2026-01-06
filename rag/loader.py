# rag/loader.py
from pathlib import Path
from typing import List, Dict
from pypdf import PdfReader
import config


class PDFLoader:
    """Load PDF documents from the data directory"""

    def __init__(self, data_dir: Path = config.DATA_DIR):
        self.data_dir = Path(data_dir)

    def load_documents(self) -> List[Dict[str, str]]:
        """Load all PDFs and return raw text with metadata"""
        documents = []

        if not self.data_dir.exists():
            print(f"Directory not found: {self.data_dir}")
            return documents

        pdf_files = list(self.data_dir.glob("*.pdf"))

        if not pdf_files:
            print(f"No PDF files found in {self.data_dir}")
            return documents

        print(f"\nLoading {len(pdf_files)} PDF(s)...")

        for pdf_path in pdf_files:
            try:
                print(f"  Loading: {pdf_path.name}")
                text = self._extract_text(pdf_path)

                if text.strip():
                    documents.append({
                        "content": text,
                        "source": pdf_path.name,
                        "path": str(pdf_path)
                    })
                    print(f"    Extracted {len(text)} characters")
                else:
                    print(f"    No text extracted")

            except Exception as e:
                print(f"    Error: {e}")

        print(f"\nLoaded {len(documents)} document(s)")
        return documents

    def _extract_text(self, pdf_path: Path) -> str:
        """Extract text from a single PDF"""
        reader = PdfReader(pdf_path)
        text = ""

        for page in reader.pages:
            text += page.extract_text() + "\n"

        return text