# -*- coding: utf-8 -*-
"""
PDF -> Text -> Chunks -> PGVector loader rewritten for the Flask project layout.

- Reads config from app/config/ingestion.yml
- Stores split text metadata to JSON files in PATH_EXTRACTION
- Uses Unstructured loader by default (configurable)
"""

from __future__ import annotations
import os
import json
from pathlib import Path
from typing import List

import yaml
from dotenv import load_dotenv
from loguru import logger

from langchain.schema import Document
from langchain.text_splitter import TokenTextSplitter
from langchain_community.document_loaders import UnstructuredFileLoader
from unstructured.cleaners.core import clean_extra_whitespace

from langchain_community.vectorstores.pgvector import PGVector
from backend.ingestion.utils.embedding_models import get_embedding_model

load_dotenv()

# Resolve project root as the parent directory that contains pyproject.toml
def find_project_root(current_path: Path) -> Path:
    for parent in [current_path] + list(current_path.parents):
        if (parent / "pyproject.toml").exists():
            return parent
    raise FileNotFoundError("Project root with 'pyproject.toml' not found.")

CURR = Path(__file__).resolve()
PROJECT_ROOT = find_project_root(CURR)

INGESTION_CFG = PROJECT_ROOT / "app" / "config" / "ingestion.yml"
with open(INGESTION_CFG, "r") as f:
    CFG = yaml.safe_load(f)

PATH_INPUT = PROJECT_ROOT / CFG.get("PATH_RAW_PDF", "data/raw")
PATH_EXTRACTION = PROJECT_ROOT / CFG.get("PATH_EXTRACTION", "data/extraction")
COLLECTION_NAME = CFG.get("COLLECTION_NAME", "docs")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

class PDFExtractionPipeline:
    def __init__(self):
        logger.info("Initializing PDFExtractionPipeline")
        self.embedding_model = get_embedding_model()
        self.connection_str = PGVector.connection_string_from_db_params(
            driver="psycopg2",
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
        )
        logger.debug(f"Connection string ready for host={DB_HOST}")

    def _load_docs(self, dir_path: Path) -> List[Document]:
        documents: List[Document] = []
        if not dir_path.exists():
            logger.warning(f"Input folder not found: {dir_path}")
            return documents

        for entry in sorted(dir_path.iterdir()):
            if entry.suffix.lower() == ".pdf":
                logger.debug(f"Loading PDF: {entry.name}")
                try:
                    loader = UnstructuredFileLoader(
                        file_path=str(entry),
                        strategy="hi_res",
                        post_processors=[clean_extra_whitespace],
                    )
                    docs = loader.load()
                    documents.extend(docs)

                    PATH_EXTRACTION.mkdir(parents=True, exist_ok=True)
                    json_path = PATH_EXTRACTION / f"{entry.stem}.json"
                    with open(json_path, "w", encoding="utf-8") as fh:
                        json.dump([d.dict() for d in docs], fh, indent=2)
                    logger.info(f"Saved JSON extraction: {json_path}")
                except Exception as e:
                    logger.error(f"Failed to load {entry.name}: {e!r}")
        return documents

    def _split(self, docs: List[Document]):
        splitter = TokenTextSplitter(chunk_size=2200, chunk_overlap=100)
        parts = splitter.split_documents(docs)
        for d in parts:
            d.metadata["type"] = "Text"
        return parts

    def run(self, collection_name: str):
        docs = self._load_docs(PATH_INPUT)
        logger.info(f"Loaded {len(docs)} documents from {PATH_INPUT}")
        if not docs:
            logger.warning("No documents to index; exiting early")
            return

        chunks = self._split(docs)
        PGVector.from_documents(
            embedding=self.embedding_model,
            collection_name=collection_name,
            documents=chunks,
            connection_string=self.connection_str,
            pre_delete_collection=True,
        )
        logger.info(f"Indexed {len(chunks)} chunks into collection '{collection_name}'")

if __name__ == "__main__":
    logger.info("Starting PDF extraction pipeline")
    pipeline = PDFExtractionPipeline()
    pipeline.run(COLLECTION_NAME)
