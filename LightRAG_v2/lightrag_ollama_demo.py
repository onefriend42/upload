import os

from lightrag import LightRAG, QueryParam
from lightrag.llm import ollama_model_complete, ollama_embedding
from lightrag.utils import EmbeddingFunc

WORKING_DIR = "./dickens_ollama"

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

rag = LightRAG(
    working_dir=WORKING_DIR,
    llm_model_func=ollama_model_complete,  
    llm_model_name='qwen2:latest',
    embedding_func=EmbeddingFunc(
        embedding_dim=768,
        max_token_size=8192,
        func=lambda texts: ollama_embedding(
            texts, 
            embed_model="nomic-embed-text:latest"
        )
    ),
)


#with open("./book.txt") as f:
 #   rag.insert(f.read())
"""
with open("./book.txt", "r", encoding="utf-16") as f:
    rag.insert(f.read())
"""
with open("./book_2.txt", "r", encoding="utf-8") as f:
    rag.insert(f.read())
# Perform naive search
print(rag.query("这些童话是谁写的", param=QueryParam(mode="naive")))

# Perform local search
print(rag.query("这些童话是谁写的", param=QueryParam(mode="local")))

# Perform global search
print(rag.query("我有提供童话故事和线性回归相关的知识吗", param=QueryParam(mode="global")))

# Perform hybrid search
print(rag.query("我有提供童话故事和线性回归相关的知识吗", param=QueryParam(mode="hybrid")))
