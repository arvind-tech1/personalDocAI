from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pickle
import os
from openai import OpenAI

client = OpenAI(api_key="YOUR_OPENAI_API_KEY")
model = SentenceTransformer("all-MiniLM-L6-v2")

INDEX_FILE = "memory.index"
DATA_FILE = "memory.pkl"

def build_ai_memory(chunks):
    vectors = model.encode(chunks)
    dim = vectors.shape[1]

    index = faiss.IndexFlatL2(dim)
    index.add(vectors)

    faiss.write_index(index, INDEX_FILE)
    pickle.dump(chunks, open(DATA_FILE, "wb"))

def ai_search(query):
    if not os.path.exists(INDEX_FILE):
        return "Memory empty."

    index = faiss.read_index(INDEX_FILE)
    data = pickle.load(open(DATA_FILE, "rb"))

    q_vec = model.encode([query])
    D, I = index.search(q_vec, 3)

    context = "\n".join([data[i] for i in I[0]])

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are user's personal AI assistant."},
            {"role": "user", "content": f"Answer using this memory:\n{context}\n\nQuestion: {query}"}
        ]
    )

    return response.choices[0].message.content
