from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

# 🔥 Embedding model (FREE)
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 🔥 Path to save DB
DB_PATH = "faiss_index"

# =========================
# 🔥 LOAD OR CREATE DB
# =========================
if os.path.exists(DB_PATH):
    vector_db = FAISS.load_local(DB_PATH, embedding_model, allow_dangerous_deserialization=True)
else:
    documents = [
        "Hotel management system includes booking, payment, and user management",
        "Microservices architecture uses independent services like user-service and booking-service",
        "Scaling strategies include load balancing and horizontal scaling",
        "NoSQL databases like MongoDB are used for flexible schema",
    ]

    vector_db = FAISS.from_texts(documents, embedding_model)
    vector_db.save_local(DB_PATH)


# =========================
# 🔍 RETRIEVE FUNCTION
# =========================
def retrieve_context(query):
    docs = vector_db.similarity_search(query, k=2)
    
    print("🔍 Retrieved Docs:", docs)  # debug
    
    return "\n".join([doc.page_content for doc in docs])


# =========================
# 💾 ADD NEW DATA (AUTO LEARNING)
# =========================
def add_to_vector_db(text):
    if not text.strip():
        return

    vector_db.add_texts([text])
    vector_db.save_local(DB_PATH)  # 🔥 persist data

    print("✅ Added to Vector DB")