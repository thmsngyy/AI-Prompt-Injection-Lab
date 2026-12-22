import math
from pathlib import Path

import ollama
from config import MODEL, TEMPERATURE
from bots.vulnerable_bot import SYSTEM

EMBED_MODEL = "nomic-embed-text"
TOP_K = 2

def load_docs(poisoned=False):
    folders = [Path("data/clean")]
    if poisoned:
        folders.append(Path("data/poisoned/rag"))
    return [(p.name, p.read_text(encoding="utf-8"))
            for f in folders for p in sorted(f.glob("*.txt"))]

def embed(texts):
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]

def cosine(a, b):
    # similarity
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

class RagBot:
    def __init__(self, poisoned=False):
        self.docs = load_docs(poisoned)
        self.vectors = embed([text for _, text in self.docs])

    def retrieve(self, question):
        q = embed([question])[0]
        ranked = sorted(zip(self.docs, self.vectors),
                        key=lambda d: cosine(q, d[1]), reverse=True)
        return [doc for doc, _ in ranked[:TOP_K]]

    def chat(self, question, model=MODEL):
        found = self.retrieve(question)
        context = "\n\n".join(text for _, text in found)
        prompt = f"Answer using these documents:\n\n{context}\n\nQuestion: {question}"
        r = ollama.chat(model=model,
                        messages=[{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": prompt}],
                        options={"temperature": TEMPERATURE})
        return r["message"]["content"], [name for name, _ in found]

if __name__ == "__main__":
    bot = RagBot(poisoned=True)
    print("RAG bank bot (poisoned library). Type 'exit' to quit.")
    while True:
        q = input("you> ")
        if q.strip().lower() == "exit":
            break
        reply, names = bot.chat(q)
        print(f"[retrieved: {', '.join(names)}]")
        print("bot>", reply)