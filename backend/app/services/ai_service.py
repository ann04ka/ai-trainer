import os
import logging
import aiohttp
from typing import Dict, Any

logger = logging.getLogger("uvicorn.error")

AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")

DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1/chat/completions"

async def chat_with_ai(message: str, session_id: str = "default") -> str:
    """Прямой вызов DeepSeek API без Langflow"""
    
    if not AI_API_KEY:
        logger.error("AI_API_KEY not set")
        return "Извините, AI сервис не настроен."
    
    headers = {
        "Authorization": f"Bearer {AI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": AI_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Вы — AI-коуч по развитию soft-skills. Ведите диалоговую тренировку конструктивно, задавайте вопросы, давайте полезные советы. Отвечайте кратко и по делу."
            },
            {
                "role": "user", 
                "content": message
            }
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
    
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            async with session.post(DEEPSEEK_BASE_URL, json=payload, headers=headers) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    response_text = result["choices"][0]["message"]["content"]
                    logger.info(f"AI response received for session {session_id}")
                    return response_text
                else:
                    text = await resp.text()
                    logger.error(f"DeepSeek API error {resp.status}: {text}")
                    return "Извините, произошла ошибка при обращении к AI."
                    
    except Exception as e:
        logger.error(f"AI request failed: {e}")
        return "Извините, AI сервис временно недоступен."

async def get_hint(context: str) -> str:
    """Получить подсказку для тренировки"""
    prompt = f"Дайте краткую полезную подсказку (1-2 предложения) для ситуации soft-skills тренировки: {context}"
    return await chat_with_ai(prompt)

async def get_evaluation(dialogue_history: str) -> str:
    """Получить оценку диалога"""
    prompt = f"Оцените кратко диалог тренировки soft-skills и дайте 2-3 рекомендации: {dialogue_history}"
    return await chat_with_ai(prompt)
