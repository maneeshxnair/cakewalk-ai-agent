# Phase 4: Retrieval Setup using Chroma

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


def create_vector_store():
    # Load file
    loader = TextLoader("cake_catalogue.txt", encoding="utf-8")
    documents = loader.load()

    # Split into chunks
    text_splitter = CharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=20
    )
    docs = text_splitter.split_documents(documents)

    # Create embeddings
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    # Create Chroma DB
    db = Chroma.from_documents(
        docs,
        embeddings,
        persist_directory="chroma_db"
    )

    return db


def search_cakes(query):
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    results = db.similarity_search(query, k=3)

    return results


if __name__ == "__main__":
    # Create DB first time
    db = create_vector_store()

    print("\n--- Testing Retrieval ---\n")

    query = "price of mango cake"
    results = search_cakes(query)

    for i, res in enumerate(results):
        print(f"Result {i+1}:")
        print(res.page_content)
        print("-" * 50)