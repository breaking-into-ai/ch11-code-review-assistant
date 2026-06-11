"""Embed and store the coding-standards knowledge base."""
from pathlib import Path

import chromadb
from openai import OpenAI

client = OpenAI()


def index_standards(standards_dir: str = "standards", db_path: str = "./standards_db"):
    chroma = chromadb.PersistentClient(path=db_path)
    collection = chroma.get_or_create_collection("coding_standards")
    docs, ids = [], []
    for i, path in enumerate(sorted(Path(standards_dir).glob("*.md"))):
        for j, section in enumerate(path.read_text().split("\n## ")):
            if section.strip():
                docs.append(section.strip()[:2000])
                ids.append(f"{path.stem}-{i}-{j}")
    embeddings = [d.embedding for d in
                  client.embeddings.create(model="text-embedding-3-small", input=docs).data]
    collection.add(ids=ids, documents=docs, embeddings=embeddings)
    print(f"Indexed {len(docs)} standards sections")
