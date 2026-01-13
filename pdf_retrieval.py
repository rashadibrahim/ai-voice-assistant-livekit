from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os
# from langchain_google_genai import GenerativeModel

def retrieve_from_pdf(query, top_k=3):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    if not os.path.exists("pdf_vector_store"):
        return "PDF vector store not found. Please ingest PDFs first."
    vector_store = FAISS.load_local("pdf_vector_store", embeddings, allow_dangerous_deserialization=True)
    
    # Retrieve similar docs (multilingual query support)
    results = vector_store.similarity_search(query, k=top_k)
    
    retrieved_info = []
    for doc in results:
        info = {
            "content": doc.page_content,
            "source": doc.metadata["source"],
            "page": doc.metadata["page"]
        }
        retrieved_info.append(info)
    
    return retrieved_info



# Example usage
# query = "what is the company policy for Hours of Work?"
# results = retrieve_from_pdf(query)
# print(results)  # [{'content': '...', 'source': 'file.pdf', 'page': 5}, ...]

# Integrate with Gemini for response
# def generate_response_with_pdf(query):
#     results = retrieve_from_pdf(query)
#     context = "\n".join([f"From {r['source']} page {r['page']}: {r['content']}" for r in results])
    
#     model = GenerativeModel("gemini-pro")
#     prompt = f"Based on this context: {context}\nAnswer: {query}"
#     response = model.generate_content(prompt)
#     return response.text + f"\nSources: {', '.join([f'{r['source']} (page {r['page']})' for r in results])}"