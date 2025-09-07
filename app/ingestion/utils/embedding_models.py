# -*- coding: utf-8 -*-
"""
Embedding model utilities (cache stub + OpenAI embeddings).
"""

from __future__ import annotations
from typing import List, Union

from langchain.embeddings import CacheBackedEmbeddings
from langchain_openai import OpenAIEmbeddings
from loguru import logger

class CacheBackedEmbeddingsExtended(CacheBackedEmbeddings):
    def embed_query(self, text: str) -> List[float]:
        """Example extension adding a manual read-through cache wrapper."""
        vectors: List[Union[List[float], None]] = self.document_embedding_store.mget([text])
        text_embeddings = vectors[0]
        if text_embeddings is None:
            text_embeddings = self.underlying_embeddings.embed_query(text)
            self.document_embedding_store.mset(list(zip([text], [text_embeddings])))
        return text_embeddings

def get_embedding_model():
    """Return the underlying embeddings implementation (OpenAI)."""
    underlying = OpenAIEmbeddings()
    logger.info(f"Loaded embedding model: {getattr(underlying, 'model', 'openai')}")
    return underlying
