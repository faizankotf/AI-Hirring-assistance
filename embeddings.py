# embeddings.py
import ollama
import numpy as np

def encode(texts):
    embeddings = []

    for text in texts:
        response = ollama.embeddings(
            model="nomic-embed-text",
            prompt=text
        )
        embeddings.append(response["embedding"])

    return np.array(embeddings)


