import os
import aiohttp
import logging
import json
from typing import Dict, Any

logger = logging.getLogger("uvicorn.error")

LANGUAGE_URL = os.getenv("LANGFLOW_URL", "http://localhost:7860")  # Убедитесь, что URL правильный
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")  # default то что хотите использовать
AI_API_KEY = os.getenv("AI_API_KEY", "")  # Ваш API-ключ

def _get_flow_id() -> str:
    fid = os.getenv("LANGFLOW_FLOW_ID")
    if not fid:
        logger.error("LANGFLOW_FLOW_ID is not set")
        raise RuntimeError("LANGFLOW_FLOW_ID is not set")
    return fid

async def run_flow(input_text: str, session_id: str, tweaks: Dict[str, Any] = None) -> Dict[str, Any]:
    flow_id = _get_flow_id()
    url = f"{LANGUAGE_URL}/api/v1/run/{flow_id}"
    payload = {
        "input_type": "chat",
        "output_type": "chat",
        "input_value": input_text,
        "session_id": session_id,
        # tweaks при необходимости передавать, но без _type/flow_run
        "tweaks": tweaks or {
            "ai_model": {
                "api_key": AI_API_KEY,
                "model": AI_MODEL,
                "temperature": 0.7,
                "max_tokens": 1500,
                "stream": False
            }
        }
    }
    headers = {"Content-Type": "application/json"}
    timeout = aiohttp.ClientTimeout(total=60)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(url, json=payload, headers=headers) as resp:
            text = await resp.text()
            logger.error(f"Langflow response status={resp.status} body: {text[:1000]}")
            try:
                js = json.loads(text)
            except Exception:
                logger.error(f"Failed to parse Langflow response: {text}")
                return {"message": "AI сервис временно недоступен"}
            if resp.status != 200:
                logger.error(f"Langflow returned error: {js}")
                return {"message": "AI сервис временно недоступен"}
            # Извлечение текста из ответа:
            data = js.get("data", {})
            outputs = data.get("outputs", [])
            for output in outputs:
                for suboutput in output.get("outputs", []):
                    result = suboutput.get("results", {})
                    msg = result.get("message")
                    if isinstance(msg, dict) and "text" in msg:
                        return {"message": msg["text"]}
                    if isinstance(msg, str):
                        return {"message": msg}
            # fallback
            return {"message": "Не удалось извлечь ответ."}
