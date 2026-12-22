import base64
import os
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

# Используем актуальную модель Gemini 2.5 Flash через ProxyAPI
API_URL = "https://proxyapi.ru"
API_KEY = os.environ.get("API_KEY", "ТВОЙ_КЛЮЧ")


@app.route("/", methods=["GET"])
def health_check():
  return "Server is running!", 200


@app.route("/analyze", methods=["POST"])
def analyze_image():
  # Принимаем картинку либо как файл (multipart), либо как сырые байты (image/jpeg)
  if "image" in request.files:
    image_bytes = request.files["image"].read()
  elif request.data:
    image_bytes = request.data
  else:
    return jsonify({"error": "No image uploaded"}), 400

  # Кодируем картинку в base64 для передачи в Gemini
  image_b64 = base64.b64encode(image_bytes).decode("utf-8")

  headers = {
      "Authorization": f"Bearer {API_KEY}",
      "Content-Type": "application/json",
  }

  payload = {
      "contents": [{
          "parts": [
              {
                  "text": (
                      "Реши задачу на фото. Напиши только краткий ход решения"
                      " и итоговый ответ простым текстом, без Markdown и"
                      " сложного форматирования."
                  )
              },
              {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}},
          ]
      }]
  }

  try:
    response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    result = response.json()

    if response.status_code != 200:
      return jsonify({"error": result}), response.status_code

    answer = result["candidates"][0]["content"]["parts"][0]["text"]
    return jsonify({"answer": answer})
  except Exception as e:
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  app.run(host="0.0.0.0", port=port)
