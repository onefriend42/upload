import os
from flask import Flask, request, jsonify,send_file,render_template_string
from lightrag import LightRAG, QueryParam
from lightrag.llm import ollama_model_complete, ollama_embedding
from lightrag.utils import EmbeddingFunc
from flask_cors import CORS
import networkx as nx
from pyvis.network import Network
from bs4 import BeautifulSoup
import random

app = Flask(__name__)
CORS(app)

#判断是否存在路径
WORKING_DIR = "./dickens_ollama"

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)
#初始化qwen2的模型
rag = LightRAG(
    working_dir=WORKING_DIR,
    llm_model_func=ollama_model_complete,
    llm_model_name="qwen2",
    llm_model_max_async=4,
    llm_model_max_token_size=32768,
    llm_model_kwargs={"host": "http://localhost:11434", "options": {"num_ctx": 32768}},
    embedding_func=EmbeddingFunc(
        embedding_dim=768,
        max_token_size=8192,
        func=lambda texts: ollama_embedding(
            texts, embed_model="nomic-embed-text", host="http://localhost:11434"
        ),
    ),
)


G = nx.read_graphml("./dickens_ollama/graph_chunk_entity_relation.graphml")  
net = Network(height="100vh", notebook=False)  
net.from_nx(G)  

for node in net.nodes:  
    node["color"] = "#{:06x}".format(random.randint(0, 0xFFFFFF))  

result = net.generate_html()  
if os.path.exists("knowledge_graph.html"):  
    os.remove("knowledge_graph.html")  

    with open("knowledge_graph.html", "w", encoding="utf-8") as f:  
        f.write(result)  
              
            
