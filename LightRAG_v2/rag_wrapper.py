from typing import Literal
from lightrag import LightRAG, QueryParam
from lightrag.llm import ollama_model_complete, ollama_embedding
from lightrag.utils import EmbeddingFunc
import networkx as nx
from pyvis.network import Network
import random
import os;
from return_state import ReturnState;
from lightrag.lightrag import LightRAG
'''
TODO:
1. 将不同用户的图谱分开存放(指定不同的工作文件夹, 防止串台)
2. 持久化用户的图谱数据(存入对象存储)
'''


'''
LightRAG包装类, 用于封装LightRAG使用过程, 方便调用
'''
class RagWrapper:
    def __init__(self, working_dir: str, model: str):
        #初始化qwen2的模型
        self.working_dir = working_dir;
        if not os.path.exists(working_dir):
            os.mkdir(working_dir)
        self.rag = LightRAG(
            working_dir=working_dir,
            llm_model_func=ollama_model_complete,
            llm_model_name=model,
            embedding_func=EmbeddingFunc(
                embedding_dim=768,
                max_token_size=8192,
                func=lambda texts: ollama_embedding(
                    texts,
                    embed_model="nomic-embed-text:latest"
                )
            )
        )

    '''
    修改工作路径(存放知识图谱的位置)方法
    '''
    def set_working_dir(self, working_dir: str):
        self.rag.working_dir = working_dir;
        self.working_dir = working_dir;

    '''
    进行查询
    '''
    def query(self, query_text: str, mode: Literal['local', 'global', 'hybrid', 'naive'] = 'global'):
        if self.rag == None:
            return ReturnState(False, "模型未初始化");
        if query_text and mode in ["naive", "local", "global", "hybrid"]:
            result = self.rag.query(query_text, param=QueryParam(mode=mode))
            return ReturnState(True, result);
        else:
            return ReturnState(False, "请检查查询参数");

    '''
    上传书籍
    '''
    def upload_book(self, file, shouldInsert: bool = True):
        if file and file.filename.endswith('.txt'):
            book_content = file.read().decode('utf-8')
            print(book_content);
            if shouldInsert:
                self.rag.insert(book_content);
                return ReturnState(True, "上传成功");
            else:
                return ReturnState(True, "上传成功, 但未插入知识图谱");
        else:
            return ReturnState(False, "文件格式错误, 请上传txt文件");

    '''
    生成可视化知识图谱
    '''
    def generate_graph(self):
        try:
            # 加载知识图谱描述文件
            G = nx.read_graphml(f"./{self.working_dir}/graph_chunk_entity_relation.graphml")
            # 创建 Pyvis 网络对象
            net = Network(height="100vh", notebook=True)
            # 从 GraphML 加载网络到 Pyvis 网络对象
            net.from_nx(G)

            # 添加颜色到节点上
            for node in net.nodes:
                node["color"] = "#{:06x}".format(random.randint(0, 0xFFFFFF))

            # 从网络生成HTML内容
            html_content = net.generate_html()  # 生成 HTML 内容

            # 返回未包装的 HTML 内容
            return ReturnState(True, html_content);

        except Exception as e:
            return ReturnState(False, "生成图谱失败");

    def insert_custom_kg(self, custom_kg):
    # 通过self.rag实例调用方法
       print("1111")
       return self.rag.insert_custom_kg(custom_kg)
            
    """
    '''
    插入自定义知识图谱
    '''
    def insert_custom_kg(self, custom_kg: dict):
        try:
            if not isinstance(custom_kg, dict):
                return ReturnState(False, "输入格式错误，需要字典格式的知识图谱");
            if not all(key in custom_kg for key in ['entities', 'relationships', 'chunks']):
                return ReturnState(False, "知识图谱格式不完整，需要包含 entities, relationships 和 chunks");
            
            self.rag.insert_custom_kg(custom_kg)
            return ReturnState(True, "自定义知识图谱插入成功");
        except Exception as e:
            return ReturnState(False, f"插入失败: {str(e)}");

    '''
    通过实体名称删除实体及其相关关系
    '''
    def delete_by_entity_name(self, entity_name: str):
        try:
            if not entity_name:
                return ReturnState(False, "实体名称不能为空");
            
            self.rag.delete_by_entity(entity_name)
            return ReturnState(True, f"实体 {entity_name} 及其关联关系删除成功");
        except Exception as e:
            return ReturnState(False, f"删除失败: {str(e)}");

    '''
    通过文档ID删除文档相关的所有内容
    '''
    def delete_by_document_id(self, doc_id: str):
        try:
            if not doc_id:
                return ReturnState(False, "文档ID不能为空");
            
            self.rag.delete_by_doc_id(doc_id)
            return ReturnState(True, f"文档 {doc_id} 相关内容删除成功");
        except Exception as e:
            return ReturnState(False, f"删除失败: {str(e)}");
"""