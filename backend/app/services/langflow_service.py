# app/services/langflow_service.py

import os
import logging
import aiohttp
from typing import Dict, Any

logger = logging.getLogger("uvicorn.error")

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://langflow:7860")
LANGFLOW_API_KEY = os.getenv("LANGFLOW_API_KEY", None)
LANGFLOW_FLOW_ID = os.getenv("LANGFLOW_FLOW_ID")  # Должна быть установлена после ensure_flow_exists()

AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
AI_API_KEY = os.getenv("AI_API_KEY", "")

async def run_langflow_chat(input_text: str, session_id: str, tweaks: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Запуск flow Langflow через API с передачей текста и параметров.
    Возвращает результат или сообщение об ошибке.
    """

    if not LANGFLOW_FLOW_ID:
        logger.error("LANGFLOW_FLOW_ID is not set. Langflow flow probably not initialized.")
        return {"message": "AI сервис временно недоступен"}

    url = f"{LANGFLOW_URL}/api/v1/run/{LANGFLOW_FLOW_ID}"

    payload = {
        "input_value": input_text,
        "output_type": "chat",
        "input_type": "chat",
        "tweaks": {
            "ChatInput-AXVnJ": {
                "input_value": input_text,
                "session_id": session_id,
            },
            "ai_model": {
                "api_key": AI_API_KEY,
                "model": AI_MODEL,
                "temperature": 0.7,
                "max_tokens": 1500,
                "stream": False,
            },
        },
    }

    if tweaks:
        payload["tweaks"].update(tweaks)

    headers = {"Content-Type": "application/json"}
    timeout = aiohttp.ClientTimeout(total=60)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, json=payload, headers=headers) as resp:
                text = await resp.text()
                logger.info(f"Langflow response status={resp.status}")
                if resp.status != 200:
                    logger.error(f"Langflow error {resp.status}: {text[:500]}")
                    return {"message": "AI сервис временно недоступен"}

                js = await resp.json()

                # Попытка извлечь текст из ответа
                outputs = js.get("outputs", [])
                if outputs:
                    for output in outputs:
                        results = output.get("results", {})
                        message = results.get("message", {})
                        if isinstance(message, dict) and "text" in message:
                            return {"message": message["text"]}
                
                # Альтернативное извлечение
                data_text = js.get("data", {}).get("text")
                if data_text:
                    return {"message": data_text}

                return {"message": "Не удалось извлечь ответ из AI"}
    except Exception as e:
        logger.error(f"Langflow request failed: {e}")
        return {"message": "AI сервис временно недоступен"}
