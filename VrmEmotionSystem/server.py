from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import sys
from pathlib import Path

# 导入情感分析函数
from emotion_api import analyze_emotion

app = Flask(__name__)
CORS(app)  # 启用CORS，允许前端跨域请求

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route("/text-to-expression", methods=["POST"])
def text_to_expression():
    try:
        data = request.json
        text = data.get("text", "")
        if not text:
            return jsonify({"error": "没有提供文本"}), 400
        
        # 使用新的情感分析API
        result = analyze_emotion(text)
        if not result:
            return jsonify({"error": "情感分析失败"}), 500
        
        # 转换为前端期望的格式
        vrm_params = {
            "angry_vrm": result['vrm_params'].get('anger', 0.0),
            "happy_vrm": result['vrm_params'].get('happy', 0.0),
            "relaxed_vrm": result['vrm_params'].get('relaxed', 0.0),
            "Neutral_vrm": result['vrm_params'].get('Neutral', 0.0),
            "sad_vrm": result['vrm_params'].get('sad', 0.0),
            "Surprised_vrm": result['vrm_params'].get('Surprised', 0.0)
        }
        
        # 添加额外的分析信息
       
        print('text:',result['text'])
        print('emotion:',result['emotion'])
        print('intensity:',result['intensity'])
        print('confidence:',result['confidence'])
        print('vrm_params:',result['vrm_params'])

        return vrm_params
        
    except Exception as e:
        logger.error(f"处理文本时发生错误: {e}")
        return jsonify({"error": f"处理文本时出错: {str(e)}"}), 500
    
if __name__ == "__main__":
    app.run(debug=True, port=4000) 
    