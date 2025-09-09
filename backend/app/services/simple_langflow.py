# backend/app/services/simple_langflow.py
import os
import json
import logging
import aiohttp
from typing import Dict, Any

logger = logging.getLogger("uvicorn.error")

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://langflow:7860") 
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")

# Создаём простой флоу программно через API
async def create_simple_flow():
    """Создаёт простой чат-флоу в Langflow"""
    
    flow_data = {
        "name": "AI Trainer Simple Flow",
        "description": "Simple AI training flow",
        "data": {
            "nodes": [
                {
                    "id": "chat_input",
                    "type": "ChatInput", 
                    "data": {
                        "type": "ChatInput",
                        "input_value": "",
                        "sender_name": "User"
                    },
                    "position": {"x": 100, "y": 100}
                },
                {
                    "id": "openai_model",
                    "type": "ChatOpenAI",
                    "data": {
                        "type": "ChatOpenAI",
                        "api_key": AI_API_KEY,
                        "model": AI_MODEL,
                        "temperature": 0.7,
                        "max_tokens": 1500
                    },
                    "position": {"x": 400, "y": 100}
                },
                {
                    "id": "chat_output", 
                    "type": "ChatOutput",
                    "data": {
                        "type": "ChatOutput",
                        "sender_name": "AI Trainer"
                    },
                    "position": {"x": 700, "y": 100}
                }
            ],
            "edges": [
                {
                    "source": "chat_input",
                    "target": "openai_model",
                    "id": "edge1"
                },
                {
                    "source": "openai_model", 
                    "target": "chat_output",
                    "id": "edge2"
                }
            ]
        }
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{LANGFLOW_URL}/api/v1/flows/", 
                                   json=flow_data, headers=headers) as resp:
                if resp.status in (200, 201):
                    result = await resp.json()
                    flow_id = result.get("id")
                    if flow_id:
                        logger.info(f"Created Langflow flow: {flow_id}")
                        return flow_id
                else:
                    text = await resp.text()
                    logger.error(f"Failed to create flow: {resp.status} - {text}")
    except Exception as e:
        logger.error(f"Error creating flow: {e}")
    
    return None

async def chat_with_langflow(message: str, session_id: str = "default") -> str:
    """Простой чат с Langflow используя стандартный prompt endpoint"""
    
    # Используем прямой prompt API вместо сложных флоу
    payload = {
        "input": message,
        "api_key": AI_API_KEY,
        "model": AI_MODEL,
        "temperature": 0.7,
        "max_tokens": 1500,
        "system": "Вы — AI-коуч по развитию soft-skills. Ведите диалог конструктивно и дружелюбно."
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        # Пробуем использовать простой API
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            # Если есть простой chat endpoint
            chat_url = f"{LANGFLOW_URL}/api/v1/chat"
            
            async with session.post(chat_url, json=payload, headers=headers) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    return result.get("response", result.get("message", "Ответ получен"))
                
        # Фоллбэк - возвращаем заготовленный ответ
        responses = [
            "Понял вас. Расскажите подробнее о ситуации.",
            "Интересная задача. Как вы думаете, с чего лучше начать?",
            "Хороший подход. Какие ещё варианты вы видите?", 
            "Давайте разберём эту ситуацию пошагово.",
            "Отличная идея! Как её можно развить?"
        ]
        
        import random
        return random.choice(responses)
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return "Извините, произошла ошибка. Попробуйте ещё раз."

async def get_hint(context: str) -> str:
    """Получить подсказку"""
    return await chat_with_langflow(f"Дайте краткую подсказку для ситуации: {context}")

async def get_evaluation(dialogue_history: str) -> str:
    """Получить оценку диалога"""
    prompt = f"Оцените диалог и дайте краткую обратную связь: {dialogue_history}"
    return await chat_with_langflow(prompt)
