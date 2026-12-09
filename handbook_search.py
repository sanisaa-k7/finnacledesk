"""The handbook search (Module 2), shared by the desk and, from Module 3, the MCP server.

Given: open_collection() and embed_question(). Yours to fill: search() and found_rule_ids().
Nothing here is traced: handler.py traces the search as one step of the message's trace.
"""

import ctypes
import logging
import os
import platform
import re
from pathlib import Path
from typing import List

import chromadb
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

PROJECT_FOLDER = Path(__file__).parent.absolute()
CHROMA_DATA_DIR = PROJECT_FOLDER / "chroma_data"
COLLECTION_NAME = "finance_handbook"
TOP_K = 5  # how many passages a search returns, best first
RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")  # a rule ID such as FIN-001 or AUTO-001


def _fix_windows_stream_limit():
    """Raise the Windows C runtime's open-file limit, which Chroma can exceed."""
    if platform.system() != "Windows":
        return
    try:
        if ctypes.cdll.msvcrt._getmaxstdio() < 2048:
            ctypes.cdll.msvcrt._setmaxstdio(2048)
    except Exception:
        pass


def open_collection():
    """Given: the Chroma collection that build_index.py filled (one passage per rule, cosine distance)."""
    _fix_windows_stream_limit()
    if not CHROMA_DATA_DIR.exists():
        raise FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")
    client = chromadb.PersistentClient(path=str(CHROMA_DATA_DIR),
                                       settings=chromadb.Settings(anonymized_telemetry=False))
    return client.get_collection(name=COLLECTION_NAME)


def embed_question(question: str) -> List[float]:
    """Given: the question as a vector, made by the same embedding model as the passages.

    One types.Content per text, and the task type RETRIEVAL_QUERY (the passages used RETRIEVAL_DOCUMENT).
    """
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    result = client.models.embed_content(
        model="gemini-embedding-2",
        contents=types.Content(parts=[types.Part(text=question)]),
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return result.embeddings[0].values


def search(question: str) -> List[dict]:
    """Return the TOP_K handbook passages closest to the question, best first.

    Use embed_question() and open_collection(), then the collection's query(). Each passage is a dict
    with rule_id, title, text and source (from the passage's metadata), and score: how close it is,
    from 0 to 1, which is 1 minus the cosine distance Chroma returns.
    """
    # Step 1: Get the question vector (embedding)
    query_vector = embed_question(question)
    
    # Step 2: Get the Chroma collection (pre-built index)
    collection = open_collection()
    
    # Step 3: Query the collection for the TOP_K most similar passages
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=TOP_K
    )
    
    # Step 4: Build passage dicts from results
    passages = []
    
    # Check if we got any results (index might be empty)
    if results['ids'] and results['ids'][0]:
        # Loop through each result
        for i in range(len(results['ids'][0])):
            # Extract the rule ID
            rule_id = results['ids'][0][i]
            
            # Extract the cosine distance
            distance = results['distances'][0][i]
            
            # Extract the metadata (contains title, text, source)
            metadata = results['metadatas'][0][i]
            
            # Calculate score: 1 - distance, clamped to [0, 1]
            # Cosine distance is typically 0-2, so we ensure score stays valid
            score = max(0.0, min(1.0, 1 - distance))
            
            # Build the passage dict
            passages.append({
                "rule_id": rule_id,
                "title": metadata["title"],
                "text": metadata["text"],
                "source": metadata["source"],
                "score": score
            })
    
    # Step 5: Return passages (already sorted best-first by Chroma)
    return passages


def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """The rule IDs the reply mentions that the search actually found, in the order the reply first names them.

    A rule ID the search didn't find (for example a made-up FIN-099) is never in the list, so the desk
    never shows it as a source.
    """
    # Step 1: Build a set of rule IDs that the search found (for fast lookup)
    found_ids = {p["rule_id"] for p in passages}
    
    # Step 2: Find all rule IDs mentioned in the reply
    mentioned = RULE_ID.findall(reply)
    
    # Step 3-4: Filter, normalize, and deduplicate while preserving order
    result = []
    seen = set()
    
    for rule_id in mentioned:
        # Normalize to uppercase (Gemini might use lowercase or mixed case)
        rule_id = rule_id.upper()
        
        # Keep only if: (1) search found it, and (2) we haven't added it yet
        if rule_id in found_ids and rule_id not in seen:
            result.append(rule_id)
            seen.add(rule_id)
    
    return result
