# -*- coding: utf-8 -*-
"""
RAG / QA endpoint using LangChain + PGVector.

Endpoint preserved:
- POST /api/v1/qa/chat
  body: {"message": "<user question>"}
  returns: {"data": "<answer string>"}

We also require a Bearer token like the previous project. The validation in Flask
is done manually from the Authorization header.
"""

from __future__ import annotations
from typing import List
import os
import yaml

from flask import Blueprint, request, jsonify, abort
from jose import jwt, JWTError

from backend.config import settings
from backend.db import get_session
from backend.models.user import User
from backend.security import ALGORITHM

# LangChain imports
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores.pgvector import PGVector
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

qa_bp = Blueprint("qa", __name__)

# Load chat configuration (prompts, model settings)
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "config", "chat.yml")
with open(os.path.abspath(CONFIG_PATH), "r") as f:
    _cfg = yaml.safe_load(f)
CHAT_CFG = _cfg.get("CHAT_CONFIG", {})

# Simple in-memory chat history (ephemeral). Real apps should persist per-user.
CHAT_HISTORY: List = [AIMessage(content="Hello, I am a bot. How can I help you?")]

def _authorize_request() -> User:
    """Decode Bearer token and load user or abort with proper status."""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        abort(403, description="Missing or invalid Authorization header")
    token = auth.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, settings.SECRET_KEY_ACCESS_API, algorithms=[ALGORITHM])
    except JWTError:
        abort(403, description="Could not validate credentials")

    user_id = payload.get("sub")
    if user_id is None:
        abort(403, description="Invalid token payload")

    with get_session() as session:
        user = session.get(User, int(user_id))
        if not user:
            abort(404, description="User not found")
        if not user.is_active:
            abort(400, description="Inactive user")
        return user

def _build_vector_store():
    embeddings = OpenAIEmbeddings()
    store = PGVector(
        collection_name="docs",
        connection_string=settings.SYNC_DATABASE_URI,
        embedding_function=embeddings,
    )
    return store

@qa_bp.post("/chat")
def chat_action():
    # Auth check (kept consistent with previous project behavior)
    _authorize_request()

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        abort(400, description="Body must include non-empty 'message'")

    # Build vector store + retriever
    store = _build_vector_store()
    retriever = store.as_retriever()

    # Choose LLM
    model_name = CHAT_CFG.get("LLM_MODEL", "gpt-4-turbo-preview")
    llm = ChatOpenAI(model_name=model_name)

    # History-aware retriever prompt
    retriever_prompt = ChatPromptTemplate.from_messages([
        MessagesPlaceholder(variable_name="chat_history"),
        ("user", "{input}"),
        (
            "user",
            "Given the above conversation, generate a search query to look up in order to get information relevant to the conversation",
        ),
    ])

    history_aware = create_history_aware_retriever(llm, retriever, retriever_prompt)

    # Answer prompt that stuffs documents into context
    answer_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Answer the user's questions based on the below context:

{context}",
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        ("user", "{input}"),
    ])
    stuff_chain = create_stuff_documents_chain(llm, answer_prompt)

    rag_chain = create_retrieval_chain(history_aware, stuff_chain)

    # Execute chain with the rolling in-memory history
    user_msg = HumanMessage(content=message)
    result = rag_chain.invoke({"chat_history": CHAT_HISTORY, "input": user_msg})

    CHAT_HISTORY.append(user_msg)
    CHAT_HISTORY.append(AIMessage(content=result.get("answer", "")))

    return jsonify({"data": result.get("answer", "")})
