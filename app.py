from flask import Flask, request, jsonify
import requests
import base64
import os

app = Flask(__name__)

# Используем актуальную модель Gemini через ProxyAPI
API_URL = "https://proxyapi.ru"
API_KEY = os.environ.get("API_KEY", "")

@app.route('/', methods=['GET'])
def home():
    return "AI Calculator Server is running!"

@app.route('/analyze', methods=['POST'])
def analyze_image():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    image_bytes = file.read()
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    mime_type = file.content_type or "image/jpeg"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [{
            "parts": [
                {"text": "Реши задачу на фото. Напиши краткий пошаговый ход решения и итоговый ответ простым текстом."},
                {
                    "inline_data": {
                        "mime_type": mime_type,
                        "data": image_b64
                    }
                }
            ]
        }]
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        result = response.json()
        
        if "candidates" in result:
            answer = result['candidates'][0]['content']['parts'][0]['text']
            return jsonify({"answer": answer})
        else:
            return jsonify({"error": result}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
