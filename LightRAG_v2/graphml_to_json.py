import xml.etree.ElementTree as ET  
import json  

def graphml_to_json(graphml_str):  
    # 解析GraphML  
    root = ET.fromstring(graphml_str)  
    
    # 创建数据存储结构  
    ns = {'ns': 'http://graphml.graphdrawing.org/xmlns'}  
    nodes = []  
    edges = []  
    
    # 构建字段映射表  
    key_map = {}  
    for key in root.findall('ns:key', ns):  
        key_id = key.get('id')  
        key_map[key_id] = {  
            'name': key.get('attr.name'),  
            'type': key.get('attr.type'),  
            'for': key.get('for')  
        }  
    
    # 解析节点数据  
    for node in root.findall('.//ns:node', ns):  
        node_data = {'id': node.get('id').strip('"')}  # 去除转义引号  
        
        # 提取节点属性  
        for data in node.findall('ns:data', ns):  
            key_id = data.get('key')  
            field = key_map[key_id]['name']  
            value = data.text.strip('"') if data.text else ''  
            
            # 处理特殊字段类型  
            if key_map[key_id]['type'] == 'long':  
                value = int(value) if value.isdigit() else 0  
                
            node_data[field] = value  
        
        nodes.append(node_data)  
    
    # 解析边数据  
    for edge in root.findall('.//ns:edge', ns):  
        edge_data = {  
            'from': edge.get('source').strip('"'),  
            'to': edge.get('target').strip('"')  
        }  
        
        # 提取边属性  
        for data in edge.findall('ns:data', ns):  
            key_id = data.get('key')  
            field = key_map[key_id]['name']  
            value = data.text.strip('"') if data.text else ''  
            
            # 类型转换  
            if key_map[key_id]['type'] == 'long':  
                value = int(value) if value.isdigit() else 0  
                
            edge_data[field] = value  
        
        edges.append(edge_data)  
    
    return {'nodes': nodes, 'edges': edges}  

# 使用示例  
if __name__ == "__main__":  
    with open('.\dickens_ollama\graph_chunk_entity_relation.graphml', 'r', encoding='utf-8') as f:  
        graphml_data = f.read()  
    
    json_data = graphml_to_json(graphml_data)  
    
    # 保存结果  
    with open('.\dickens_ollama\output.json', 'w', encoding='utf-8') as f:  
        json.dump(json_data, f, ensure_ascii=False, indent=2)  