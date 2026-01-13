import pandas as pd
from langchain_community.document_loaders import TextLoader  # For reference
from langchain_classic.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import os

def ingest_excel(file_path, sheet_name=0):
    documents = []
    input_files = []
    if file_path.endswith('.xlsx'): # in case a single excel file is given
      input_files = [(file_path, os.path.basename(file_path))]
    else:
    # look for all excels in the directory
      input_files = [(os.path.join(file_path, f), f) for f in os.listdir(file_path) if f.endswith('.xlsx')]
    if not input_files:
        print("No Excel files found in the specified directory.")
        return False
    # check if the store already exists
    if os.path.exists("excel_vector_store"):
        print("Vector store already exists.")
        return True
    
    for file_dir, filename in input_files:
      df = pd.read_excel(file_dir, sheet_name=sheet_name, engine='openpyxl')
      columns = df.columns.tolist()  # Get column names
      for row_idx, row in df.iterrows():  # Row index starts from 0, but we'll use 1-based for user-friendly
          row_content = " | ".join([f"{col}: {row[col]}" for col in columns if pd.notna(row[col])])
          doc = Document(
              page_content=row_content,
              metadata={"source": filename, "row": row_idx + 1}
          )
          documents.append(doc)
    
    # Optional: Split if rows are very long
    text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = text_splitter.split_documents(documents)
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(split_docs, embeddings)
    vector_store.save_local("excel_vector_store")
    return True

# Example usage
# vector_store = ingest_excel(os.getcwd())  # Ingest all Excels in current directory and create vector store