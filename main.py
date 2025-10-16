from flask import Flask, request, jsonify, send_from_directory
import json, os
from utils.ai_client import generate_response, summarize

app = Flask(__name__)

MEMORY_FILE = "data/memory.json"

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "w") as f:
            json.dump({}, f)
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

@app.route("/")
def home():
    return send_from_directory("static", "index.html")

@app.route("/train", methods=["POST"])
def train():
    user_id = request.form.get("user_id", "default_user")
    text = request.form.get("text", "")
    memory = load_memory()

    if user_id not in memory:
        memory[user_id] = {"texts": [], "summary": ""}

    if text:
        memory[user_id]["texts"].append(text)
        memory[user_id]["summary"] = summarize(memory[user_id]["texts"])
        save_memory(memory)
        return jsonify({"message": "Training data added successfully!", "summary": memory[user_id]["summary"]})
    return jsonify({"error": "No text received"}), 400

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_id = data.get("user_id", "default_user")
    message = data.get("message", "")

    memory = load_memory()
    user_memory = memory.get(user_id, {"summary": "", "texts": []})
    summary = user_memory.get("summary", "")

    prompt = f"You are simulating a person with this personality: {summary}\nUser says: {message}\nRespond naturally in their tone."
    reply = generate_response(prompt)
    return jsonify({"reply": reply})

@app.route("/train_ui")
def train_ui():
    return send_from_directory("static", "train.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
