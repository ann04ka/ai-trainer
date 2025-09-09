import os
import aiohttp
import logging
import json
from typing import Dict, Any

logger = logging.getLogger("uvicorn.error")

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://langflow:7860")  # Исправлено
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
AI_API_KEY = os.getenv("AI_API_KEY", "")

def _get_flow_id() -> str:
    fid = os.getenv("LANGFLOW_FLOW_ID")
    if not fid:
        logger.error("LANGFLOW_FLOW_ID is not set")
        raise RuntimeError("LANGFLOW_FLOW_ID is not set")
    return fid

async def run_flow(input_text: str, session_id: str, tweaks: Dict[str, Any] = None) -> Dict[str, Any]:
    flow_id = _get_flow_id()
    url = f"{LANGFLOW_URL}/api/v1/run/{flow_id}"
    
    # Правильная структура payload
    payload = {
        "input_value": input_text,
        "output_type": "chat",
        "input_type": "chat",
        "tweaks": {
            "ChatInput-AXVnJ": {
                "input_value": input_text,
                "session_id": session_id
            },
            "ai_model": {
                "api_key": AI_API_KEY,
                "model": AI_MODEL,
                "temperature": 0.7,
                "max_tokens": 1500,
                "stream": False
            }
        }
    }
    
    # Добавить дополнительные tweaks если переданы
    if tweaks:
        payload["tweaks"].update(tweaks)
        
    headers = {"Content-Type": "application/json"}
    timeout = aiohttp.ClientTimeout(total=60)
    
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.post(url, json=payload, headers=headers) as resp:
                text = await resp.text()
                logger.info(f"Langflow response status={resp.status}")
                
                if resp.status != 200:
                    logger.error(f"Langflow error {resp.status}: {text[:500]}")
                    return {"message": "AI сервис временно недоступен"}
                
                js = json.loads(text)
                
                # Правильное извлечение ответа
                try:
                    outputs = js.get("outputs", [])
                    if outputs and len(outputs) > 0:
                        for output in outputs:
                            results = output.get("results", {})
                            message = results.get("message", {})
                            if isinstance(message, dict) and "text" in message:
                                return {"message": message["text"]}
                    
                    # Альтернативный путь извлечения
                    data = js.get("data", {})
                    if "text" in data:
                        return {"message": data["text"]}
                        
                except Exception as e:
                    logger.error(f"Failed to extract message: {e}")
                
                return {"message": "Не удалось извлечь ответ из AI"}
                
        except Exception as e:
            logger.error(f"Langflow request failed: {e}")
            return {"message": "AI сервис временно недоступен"}
