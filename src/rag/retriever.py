import chromadb
from openai import OpenAI

client = OpenAI()
chroma = chromadb.PersistentClient(path="./standards_db")


def retrieve_relevant_standards(diff_text: str, n_results: int = 3) -> list[str]:
    collection = chroma.get_collection("coding_standards")
    emb = client.embeddings.create(model="text-embedding-3-small",
                                   input=diff_text[:4000]).data[0].embedding
    results = collection.query(query_embeddings=[emb], n_results=n_results)
    return results["documents"][0]
