import pdfplumber
from langchain_community.document_loaders import TextLoader  # Not directly used, but for reference
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from dotenv import load_dotenv
import os


load_dotenv()

def ingest_pdf(file_path):
    documents = []
    input_files = []
    if file_path.endswith('.pdf'): # in case a single pdf file is given
      input_files = [(file_path, os.path.basename(file_path))]
    else:
    # look for all pdfs in the directory
      input_files = [(os.path.join(file_path, f), f) for f in os.listdir(file_path) if f.endswith('.pdf')]
    
    if not input_files:
        print("No PDF files found in the specified directory.")
        return False
    # check if the store already exists
    if os.path.exists("pdf_vector_store"):
        print("Vector store already exists.")
        return True
    
    for file_dir, filename in input_files:
       with pdfplumber.open(file_dir) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""  # Handles Arabic/English
            if text.strip():  # Skip empty pages
              doc = Document(
                  page_content=text,
                  metadata={"source": filename, "page": page_num}
              )
              documents.append(doc)
    
    # Split into smaller chunks if needed (e.g., for long pages)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    split_docs = text_splitter.split_documents(documents)
    

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Create vector store
    vector_store = FAISS.from_documents(split_docs, embeddings)
    vector_store.save_local("pdf_vector_store")  # Save for reuse
    return True

# Example usage
# print(ingest_pdf(os.getcwd()))  # Ingest all PDFs in current directory and create vector store