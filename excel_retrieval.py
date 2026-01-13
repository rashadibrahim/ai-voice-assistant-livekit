from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os
# from google.generativeai import GenerativeModel

def retrieve_from_excel(query, top_k=3):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    if not os.path.exists("excel_vector_store"):
        return "Excel vector store not found. Please ingest Excel files first."
    vector_store = FAISS.load_local("excel_vector_store", embeddings, allow_dangerous_deserialization=True)
    
    results = vector_store.similarity_search(query, k=top_k)
    
    retrieved_info = []
    for doc in results:
        info = {
            "content": doc.page_content,
            "source": doc.metadata["source"],
            "row": doc.metadata["row"],
        }
        retrieved_info.append(info)
    
    if not retrieved_info:
        retrieved_info.append({
            "content": "No relevant information found in the Excel files.",
            "source": None,
            "row": None,
        })

    return retrieved_info

# Example usage
# query = "Opening Stock for laptops"  
# results = retrieve_from_excel(query)
# print(results)  


# # Integrate with Gemini
# def generate_response_with_excel(query):
#     results = retrieve_from_excel(query)
#     context = "\n".join([f"From {r['source']} row {r['row']} (columns: {r['columns']}): {r['content']}" for r in results])
    
#     model = GenerativeModel("gemini-pro")
#     prompt = f"Based on this context: {context}\nAnswer: {query}"
#     response = model.generate_content(prompt)
#     return response.text + f"\nSources: {', '.join([f'{r['source']} (row {r['row']}, columns: {r['columns']})' for r in results])}"