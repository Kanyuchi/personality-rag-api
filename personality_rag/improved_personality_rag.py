"""Improved Personality RAG System - Simple, Reliable, Accurate"""

import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
import torch
import re

# MBTI to personality name mapping
MBTI_TO_NAME = {
    "INTJ": "Architect", "INTP": "Logician",
    "ENTJ": "Commander", "ENTP": "Debater",
    "INFJ": "Advocate", "INFP": "Mediator",
    "ENFJ": "Protagonist", "ENFP": "Campaigner",
    "ISTJ": "Logistician", "ISFJ": "Defender",
    "ESTJ": "Executive", "ESFJ": "Consul",
    "ISTP": "Virtuoso", "ISFP": "Adventurer",
    "ESTP": "Entrepreneur", "ESFP": "Entertainer"
}

class ImprovedPersonalityRAG:
    """Improved RAG system with MBTI code normalization."""

    def __init__(self, chroma_path, embedding_model="BAAI/bge-base-en-v1.5"):
        device = "cuda" if torch.cuda.is_available() else "cpu"

        self.embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={"device": device},
            encode_kwargs={"normalize_embeddings": True}
        )

        self.client = chromadb.PersistentClient(path=chroma_path)
        self.collection = self.client.get_collection("personality_profiles_improved")
        self.mbti_to_name = MBTI_TO_NAME

    def normalize_query(self, question):
        """Extract and normalize MBTI codes in query."""
        detected_personality = None
        normalized_question = question

        for mbti_code, personality_name in self.mbti_to_name.items():
            if re.search(r'\b' + mbti_code + r'\b', question, re.IGNORECASE):
                detected_personality = personality_name
                normalized_question = re.sub(
                    r'\b' + mbti_code + r'\b',
                    personality_name,
                    normalized_question,
                    flags=re.IGNORECASE
                )
                break

        return normalized_question, detected_personality

    def query(self, question, n_results=5, personality_filter=None,
              category_filter=None, group_filter=None, mbti_filter=None):
        """Query with automatic MBTI detection."""
        # Normalize query
        normalized_question, detected_personality = self.normalize_query(question)

        # Build filters
        conditions = []

        if mbti_filter and mbti_filter.upper() in self.mbti_to_name:
            conditions.append({"personality_name": self.mbti_to_name[mbti_filter.upper()]})
        elif detected_personality:
            conditions.append({"personality_name": detected_personality})
        elif personality_filter:
            conditions.append({"personality_name": personality_filter})

        if category_filter:
            conditions.append({"category": category_filter})
        if group_filter:
            conditions.append({"group": group_filter})

        where_filter = None
        if len(conditions) == 1:
            where_filter = conditions[0]
        elif len(conditions) > 1:
            where_filter = {"$and": conditions}

        # Query
        query_embedding = self.embeddings.embed_query(normalized_question)
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )

    def get_context(self, question, **filters):
        """Get formatted context for LLM."""
        results = self.query(question, **filters)
        context_parts = []
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            context_parts.append(
                f"[{meta['personality_name']} ({meta['mbti_code']}) - {meta['category']}]\n{doc}"
            )
        return "\n\n---\n\n".join(context_parts)

# Usage:
# rag = ImprovedPersonalityRAG("/content/drive/MyDrive/Bundle/chroma_db_improved")
# results = rag.query("INTJ career advice")  # Automatically routes to Architect
