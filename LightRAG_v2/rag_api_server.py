from flask import Flask, Request, request, jsonify, render_template_string
from flask_cors import CORS
from rag_wrapper import RagWrapper
from return_state import FileReturnState
import asyncio
from lightrag.lightrag import LightRAG

app = Flask(__name__)
CORS(app)

#指定工作路径
WORKING_DIR = "./graph_data";
rag = RagWrapper(WORKING_DIR, model="qwen2m");

def check_file_legitimate(request: Request):
    if 'file' not in request.files:
        return FileReturnState(False, "No file part", None);
    file = request.files['file']
    if file.filename == '':
        return FileReturnState(False, "No selected file", None);
    return FileReturnState(True, "", file);

#上传书籍的接口
@app.route('/upload_book', methods=['POST'])
def upload_book():
    get_file = check_file_legitimate(request);
    if not get_file.get_state():
        return jsonify({"error": get_file.get_payload()}), 400
    else:
        result = rag.upload_book(get_file.get_file(), shouldInsert=True);
        if(result.get_state()):
            return jsonify({"message": "Book uploaded and inserted successfully."}), 200
        else:
            return jsonify({"error": result.get_payload()}), 400
    
#查询书籍的接口，默认是global查询，可选择查询模式；测试成功
@app.route('/query', methods=['POST'])
def query():
    data = request.json
    if data is None:
        return jsonify({"error": "Invalid request data"}), 40
    
    query_text = data.get('query_text')
    mode = data.get('mode', 'global') 

    result = rag.query(query_text, mode=mode);

    if result.get_state():
        return jsonify({"result": result.get_payload()}), 200
    return jsonify({"error": result.get_payload()}), 400

#知识图谱可视化的接口；已经实现，返回：生成的图形并将 HTML 内容直接返回；
@app.route('/generate-graph', methods=['GET'])
def generate_graph():
    try:
        result = rag.generate_graph();
        if result.get_state():
            return render_template_string(result.get_payload());
        return jsonify({"error": result.get_payload()}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
#插入实体 ok   
@app.route('/insert-custom-kg', methods=['POST', 'OPTIONS'])
def insert_custom_kg():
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
        result = rag.insert_custom_kg(data)
        
        # Return success response
        return jsonify({"message": "知识图谱插入成功"}), 200
            
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500
    """
async def setup():
    await rag.insert_custom_kg(custom_kg)
    """
"""
#增加实体关系
@app.route('/insert-custom',methods=['POST'])
def insert_custom():
    try:
        data=request.json
        if not data:
            return jsonify({"error":"请求数据不能为空"}),400
        
        required_keys = ['entities','relationships','chunks']
        if not all(key in data for key in required_keys):
            return jsonify({"error":"亲，给予的知识图谱数据不完整呢"})
        
        result = rag.insert_custom_kg(data)

        if result.get_state():
            return jsonify({"message":result.get_payload()}),200
        else:
            return jsonify({"error":result.get_payload}),400
    except Exception as e:
          return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500
"""

"""
# 删除实体接口
@app.route('/delete-entity/<entity_name>', methods=['DELETE'])
def delete_entity(entity_name):
    try:
        if not entity_name:
            return jsonify({"error": "实体名称不能为空"}), 400
            
        result = rag.delete_by_entity_name(entity_name)
        
        if result.get_state():
            return jsonify({"message": result.get_payload()}), 200
        else:
            return jsonify({"error": result.get_payload()}), 400
            
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500

# 删除文档接口
@app.route('/delete-document/<doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    try:
        if not doc_id:
            return jsonify({"error": "文档ID不能为空"}), 400
            
        result = rag.delete_by_document_id(doc_id)
        
        if result.get_state():
            return jsonify({"message": result.get_payload()}), 200
        else:
            return jsonify({"error": result.get_payload()}), 400
            
    except Exception as e:
        return jsonify({"error": f"处理请求时发生错误: {str(e)}"}), 500



    """
#启动服务
def run_lightRAG_server():
    app.run(port=11111);

if __name__ == '__main__':
  run_lightRAG_server();
