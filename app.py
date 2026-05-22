from flask import Flask, jsonify, request
import os
import json
from flask_cors import CORS
from google import genai
from google.genai import types
from dotenv import load_dotenv

# importanto as Constantes
from config import CARDS_SCHEMA, SYSTEM_INSTRUCTION

# Carrega as variáveis de ambiente e inicia o Gemini
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

# Inicializa o Flask
app = Flask(__name__)
CORS(app)

def generate_flashcard(subject,content,amount):
    prompt_content = f"Crie {amount} flashcards de {subject} sobre o conteudo de {content}"
    
    # Faz a chamada para o modelo pedindo uma resposta estruturada em JSON
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents = prompt_content,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json", # Força a saída em formato JSON
            response_schema=CARDS_SCHEMA,       # Segue o esquema do config.py
        )
    )
    return response.text

#==============================
#           ROTAS
#==============================

# Root
@app.route('/')
def root():
    return jsonify({
        "status":"success",
        "message":"Flashcards generation API",
        "version":"1.0"
    }),200
    
@app.route('/generate', methods=['POST'])
def generate():
    #pegando os valores enviados pelo JSON
    data = request.get_json()
    
    # Validação (1) do JSON eviado pelo front
    if not data or "subject" not in data or "content" not in data or "amount" not in data:
        return jsonify({
            "status":"error",
            "message":"Por favor envie os valores de (matéria, quantidade e conteúdo no formato JSON)"
        }),400
    
    amount = int(data.get("amount"))
    if amount < 1:
        return jsonify({
            "status":"error",
            "message":"Erro, deve ter pelo menos 1 card"
        }),400
        
    subject = data.get("subject")
    content = data.get("content")
    
    try:
    # Pede para o Gemini gerar os flashcards (retorna como string JSON)
        flashcards_json_string = generate_flashcard(subject,content,amount)
        
        # Converte a string JSON em Dicionário Python para o Flask organizar a resposta
        flashcards_estruturados = json.loads(flashcards_json_string)
        
        return jsonify({
            "status": "success",
            "subject": subject,
            "content": content,
            "amount": amount,
            "dados_flashcards": flashcards_estruturados
        }), 200
    
    except Exception as error:
        return jsonify({
            "status":"error",
            "message": f"Erro ao gerar os flashcards: {str(error)}"
        })
    


# Executa o sevidor local
if __name__ == "__main__":
    app.run(debug=True)
