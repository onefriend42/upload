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
from graphml_to_json import graphml_to_json

app = Flask(__name__)
CORS(app)

#判断是否存在路径
WORKING_DIR = "./dickens_ollama"

if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)
    print(000)
    
#初始化llm和embedding模型 graphRAG
rag = LightRAG(
    working_dir=WORKING_DIR,
    llm_model_func=ollama_model_complete,
    llm_model_name="qwen2.5:7b",
    llm_model_max_async=4,
    llm_model_max_token_size=32768,
    llm_model_kwargs={"host": "http://localhost:11434", 
                      "options": {"num_ctx": 32768},
                      "timeout": 240},
    embedding_func=EmbeddingFunc(
        embedding_dim=768,
        max_token_size=8192,
        func=lambda texts: ollama_embedding(
            texts, embed_model="nomic-embed-text", host="http://localhost:11434"
        ),
    ),
    chunk_token_size=1200,  
    chunk_overlap_token_size=600, 
    addon_params={"relation_extract_policy":"redical"},
    embedding_cache_config = {
        "enabled": False,
        "similarity_threshold": 0.95,
        "use_llm_check": False
    }

)
print(111)
#上传书籍的接口，尚未测试; ok
@app.route('/upload_book', methods=['POST'])
def upload_book():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and file.filename.endswith('.txt'):
        book_content = file.read().decode('utf-8')
        rag.insert(book_content)
        print("success")
        return jsonify({"message": "Book uploaded and inserted successfully."}), 200
    
    return jsonify({"error": "Invalid file format. Only .txt files are allowed."}), 400
#查询书籍的接口，默认是global查询，可选择查询模式；测试成功 ok
@app.route('/query', methods=['POST'])
def query():
    data = request.json
    query_text = data.get('query_text')
    mode = data.get('mode', 'global') 

    if query_text and mode in ["naive", "local", "global", "hybrid"]:
        result = rag.query(query_text, param=QueryParam(mode=mode))
        print(result)
        return jsonify({"result": result}), 200
    return jsonify({"error": "Invalid query or mode."}), 400

# 知识图谱可视化的接口 ok；
# 优化可视化ui
@app.route('/generate-graph', methods=['GET']) 
def generate_graph():  
    try:  
        # entity_types = rag.addon_params.get("entity_types", ["ORGANIZATION", "PERSON", "GEO", "EVENT", "CATEGORY"])
        # color_dict = {}
        # if entity_types == ["ORGANIZATION", "PERSON", "GEO", "EVENT", "CATEGORY"]:
        #     color_dict = {
        #         "1": "#F0CD65",
        #         "2": "#B754F0",
        #         "3": "#5088F0",
        #         "4": "#65F084",
        #         "5": "#F55E4F"
        #     }
        # else:
        #     for entity_type in entity_types:
        #         color_dict[entity_type] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
        color_dict = {
                "0": "#F0CD65",
                "1": "#B754F0",
                "2": "#5088F0",
                "3": "#65F084",
                "4": "#F55E4F",
                "num": 0
         }

        G = nx.read_graphml("./dickens_ollama/graph_chunk_entity_relation.graphml")  
        net = Network(height="100vh", notebook=False)  
        net.from_nx(G)  

        for node in net.nodes:  
            entity_type = node["entity_type"].replace('"', '').replace('=','')
            if entity_type not in color_dict:
                if color_dict["num"] < 5 :
                    color_dict[entity_type] = color_dict[str(color_dict["num"])]
                    color_dict["num"] += 1
                else:
                    color_dict[entity_type] = "#{:06x}".format(random.randint(0, 0xFFFFFF))
            node["color"] = color_dict[entity_type]
            node["shape"] = "dot"
            node["title"] = node["description"]
            node["size"] = 10
            node["smooth"] = False

        for edge in net.edges:
            
            edge["width"] = 0.5
            edge["title"] = edge["keywords"]
            edge["smooth"] = False
            
            edge["length"] = 150

        result = net.generate_html()  
        # print('node',G.number_of_nodes())
        # print('edge',G.number_of_edges())
        if os.path.exists("knowledge_graph.html"):  
            os.remove("knowledge_graph.html")  
 
            with open("knowledge_graph.html", "w", encoding="utf-8") as f:  
                f.write(result)  
              
            return jsonify({"message": "已生成 knowledge_graph.html"})  
    
        else:  
            return jsonify({"error": result.get_payload()}), 400  
    except Exception as e:  
        return jsonify({"error": str(e)}), 500
          



#渲染图谱 ok
@app.route('/render-graph', methods=['GET'])  
def render_graph():  
    if not os.path.exists('knowledge_graph.html'):  
        return jsonify({"error": "知识图谱文件不存在，请先生成"}), 404  
      
    with open('./dickens_ollama/graph_chunk_entity_relation.graphml', 'r', encoding='utf-8') as f:
        graphml_data = f.read()
    json_data = graphml_to_json(graphml_data)
    # print(json_data)
    return jsonify(json_data)
    #return send_file('knowledge_graph.html', mimetype='text/html') 
#插入实体 ok    
@app.route('/insert-custom-kg', methods=['POST', 'OPTIONS'])
def insert_custom_kg():
    if request.method == 'OPTIONS':
        return ''
    try:
        # Get JSON data from request
        data = request.json
        if not data:
            return jsonify({"error": "请求数据不能为空"}), 400
        
        # Validate required keys in the knowledge graph structure
        required_keys = ['entities', 'relationships', 'chunks']
        if not all(key in data for key in required_keys):
            return jsonify({"error": "知识图谱数据不完整，需要包含 entities, relationships 和 chunks"}), 400
            
        # Validate entities structure
        if not all(isinstance(entity, dict) and 'entity_name' in entity 
                  for entity in data['entities']):
            return jsonify({"error": "entities 格式错误"}), 400
            
        # Validate relationships structure
        if not all(isinstance(rel, dict) and 'src_id' in rel and 'tgt_id' in rel 
                  for rel in data['relationships']):
            return jsonify({"error": "relationships 格式错误"}), 400
            
        # Validate chunks structure
        if not all(isinstance(chunk, dict) and 'content' in chunk and 'source_id' in chunk 
                  for chunk in data['chunks']):
            return jsonify({"error": "chunks 格式错误"}), 400

        # Insert the custom knowledge graph
        print(data)
        result = rag.insert_custom_kg(data)

        print(result)
        
        # Return success response
        return jsonify({"message": "知识图谱插入成功"}), 200
            
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500
    
# 删除实体接口 ok
@app.route('/delete-entity/<entity_name>', methods=['DELETE'])
def delete_entity(entity_name):
    try:
        if not entity_name:
            return jsonify({"error": "实体名称不能为空"}), 400
        
        G = nx.read_graphml("./dickens_ollama/graph_chunk_entity_relation.graphml")   
 
        target_node = f'"{entity_name}"'

        if (target_node in G.nodes) == False :  
            return jsonify({"error": f"实体\"{entity_name}\"未在图谱中"}), 400

        result = rag.delete_by_entity(entity_name)
        
        return jsonify({"message": f"实体\"{entity_name}\"删除成功"}), 200
            
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500
    
#增加实体关系 ok
@app.route('/insert-custom',methods=['POST'])
def insert_custom():
    try:
        G = nx.read_graphml("./dickens_ollama/graph_chunk_entity_relation.graphml")

        data = request.json

        if not data:
            return jsonify({"error":"请求数据不能为空"}),400

        required_keys = ['entities','relationships','chunks']
        if not all(key in data for key in required_keys):
            return jsonify({"error":"亲，给予的知识图谱数据不完整呢"}),400

        relationship = data['relationships'][0]  

        # 获取实体ID并格式化
        src_id = relationship.get('src_id') 
        tgt_id = relationship.get('tgt_id')
        f_src_id = f'{src_id.upper()}'
        f_tgt_id = f'{tgt_id.upper()}'

        print(G.nodes)
        print(data)
        print(f_src_id)
        print(f_tgt_id)

        if(f_src_id not in G.nodes) :
            print(1)

        if (f_tgt_id not in G.nodes) :
            print(2)

        # 检查实体是否存在
        if (f_src_id not in G.nodes) or (f_tgt_id not in G.nodes):
            return jsonify({"error": f"实体\"{src_id}\"或\"{tgt_id}\"未在图谱中"}), 400
        
        # 更新关系数据中的实体ID为大写格式
        data['relationships'][0]['src_id'] = src_id.upper()
        data['relationships'][0]['tgt_id'] = tgt_id.upper()
        
        # 调用 lightrag 添加关系
        result = rag.insert_custom_kg(data)
        return jsonify({"message":"关系插入成功"}),200
       
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=11111,debug=True)




