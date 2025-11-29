import os
import pandas as pd
from langchain_community.document_loaders import CSVLoader
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def store_data():
    """
    Load data from CSVs, create embeddings, and store in ChromaDB.
    """
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not found in environment variables.")
        return

    # Define file paths
    stablecoins_file = "stablecoins_data.csv"
    stocks_file = "stocks_data.csv"
    persist_directory = "./chroma_db"

    documents = []

    # Load Stablecoins Data
    if os.path.exists(stablecoins_file):
        print(f"Loading {stablecoins_file}...")
        loader = CSVLoader(file_path=stablecoins_file)
        stablecoins_docs = loader.load()
        # Add metadata to distinguish source
        for doc in stablecoins_docs:
            doc.metadata["source_type"] = "stablecoin"
        documents.extend(stablecoins_docs)
        print(f"Loaded {len(stablecoins_docs)} stablecoin documents.")
    else:
        print(f"Warning: {stablecoins_file} not found.")

    # Load Stocks Data
    if os.path.exists(stocks_file):
        print(f"Loading {stocks_file}...")
        loader = CSVLoader(file_path=stocks_file)
        stocks_docs = loader.load()
        # Add metadata to distinguish source
        for doc in stocks_docs:
            doc.metadata["source_type"] = "stock"
        documents.extend(stocks_docs)
        print(f"Loaded {len(stocks_docs)} stock documents.")
    else:
        print(f"Warning: {stocks_file} not found.")

    if not documents:
        print("No documents to store.")
        return

    print(f"Total documents to ingest: {len(documents)}")

    # Initialize Embeddings
    print("Initializing OpenAI Embeddings...")
    embeddings = OpenAIEmbeddings()

    # Create/Update Vector Store
    print(f"Creating/Updating Chroma vector store in {persist_directory}...")
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_directory
    )

    print("Data ingestion complete.")

    # Verification Query
    print("\n--- Verification Query ---")
    query = "Find stablecoins on Ethereum"
    print(f"Query: {query}")
    results = vectorstore.similarity_search(query, k=2)

    for i, res in enumerate(results):
        print(f"\nResult {i+1}:")
        print(f"Content: {res.page_content}")
        print(f"Metadata: {res.metadata}")

if __name__ == "__main__":
    store_data()
