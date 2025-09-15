import os
import pickle

import faiss
import numpy as np
import pdfplumber
from langchain_community.llms.llamacpp import LlamaCpp
from langchain_core.output_parsers import StrOutputParser
from sentence_transformers import SentenceTransformer

# Path where we persist vectors + metadata
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "vector_data")
os.makedirs(DATA_DIR, exist_ok=True)

EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBED_DIM = 384  # all-MiniLM-L6-v2 dim

# load embedding model once
embed_model = SentenceTransformer(EMBED_MODEL_NAME)

# FAISS index & metadata files
INDEX_PATH = os.path.join(DATA_DIR, "faiss.index")
METADATA_PATH = os.path.join(DATA_DIR, "meta.pkl")


def pdf_to_text(path):
    text = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            page_text = p.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)


def chunk_text(text, chunk_size=500, overlap=50):
    """
    chunk_size in tokens ~ words here; simple split by sentences/words
    """
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i + chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap
    return chunks


def ensure_index():
    """Load existing index and metadata, or create new empty index and metadata dict."""
    if os.path.exists(INDEX_PATH) and os.path.exists(METADATA_PATH):
        index = faiss.read_index(INDEX_PATH)
        with open(METADATA_PATH, "rb") as f:
            meta = pickle.load(f)
        return index, meta
    else:
        # create new index
        index = faiss.IndexFlatL2(EMBED_DIM)
        meta = {"texts": [], "ids": []}
        return index, meta


def persist_index(index, meta):
    faiss.write_index(index, INDEX_PATH)
    with open(METADATA_PATH, "wb") as f:
        pickle.dump(meta, f)


def add_document_to_index(filename, text):
    """Chunk, embed, add to FAISS; persist index."""
    index, meta = ensure_index()
    chunks = chunk_text(text)
    embeddings = embed_model.encode(chunks, convert_to_numpy=True, show_progress_bar=False)
    # assign incremental ids
    start_id = len(meta["texts"])
    ids = list(range(start_id, start_id + len(chunks)))
    # faiss IndexFlatL2 doesn't support ids; for simplicity maintain parallel meta list
    index.add(np.ascontiguousarray(embeddings.astype(np.float32)))
    meta["texts"].extend(chunks)
    meta["ids"].extend(ids)
    persist_index(index, meta)
    return len(chunks)


def similarity_search(query, k=3):
    """
    Returns top-k chunks (strings) relevant to query.
    """
    index, meta = ensure_index()
    if len(meta["texts"]) == 0:
        return []
    q_embed = embed_model.encode([query], convert_to_numpy=True)
    D, I = index.search(np.ascontiguousarray(q_embed.astype(np.float32)), k)
    results = []
    for idx in I[0]:
        if idx < len(meta["texts"]):
            results.append(meta["texts"][idx])
    return results


from langchain_core.prompts import PromptTemplate

# point this to your downloaded model file
MODEL_PATH = os.path.join(BASE_DIR, "language_models", "mistral-7b-instruct-v0.1.Q4_K_M.gguf")
# If you're using a different GPT4All model or backend, change the constructor accordingly

# ✅ Use LangChain wrapper, not raw llama_cpp
llm = LlamaCpp(
    model_path=MODEL_PATH,
    temperature=0.1,
    max_tokens=256,
    n_ctx=2048,
)
PROMPT_TEMPLATE = """
You are a helpful support assistant for the company. Use ONLY the provided context to answer the question.
If the answer is not in the context, reply: "I don't know — please contact support@company.com".
Be concise and factual.

Context:
{context}

Conversation history:
{history}

User question:
{question}

Answer:
"""

prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)
chain = prompt | llm | StrOutputParser()


def generate_answer(question, chat_history_text, top_k=2):
    # retrieve docs
    docs = similarity_search(question, k=1)
    context = "\n\n".join(docs) if docs else ""
    history = chat_history_text or ""
    data = {"context": context, "history": history, "question": question}
    print(data)
    result = chain.invoke(data)
    return result.strip()
