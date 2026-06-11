"""One-time knowledge base setup. Put your coding standards as .md files in ./standards"""
from src.rag.indexer import index_standards

if __name__ == "__main__":
    index_standards()
