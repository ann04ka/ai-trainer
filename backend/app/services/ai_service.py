import httpx
import json
import os
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.provider = os.getenv("AI_PROVIDER", "deepseek")  # deepseek, openai
        self.api_key = os.getenv("AI_API_KEY")
        self.model = os.getenv("AI_MODEL", "deepseek-chat")

        if self.provider == "deepseek":
            self.base_url = "https://api.deepseek.com/v1"
        elif self.provider == "openai":
            self.base_url = "https://api.openai.com/v1"
        else:
            raise ValueError(f"Неподдерживаемый провайдер AI: {self.provider}")

    async def generate_response(
        self, 
        system_prompt: str, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7,
        max_tokens: int = 1500
    ) -> Dict[str, Any]:
        """Генерация ответа от AI модели"""

        try:
            # Подготовка сообщений для API
            api_messages = [{"role": "system", "content": system_prompt}]
            api_messages.extend(messages)

            payload = {
                "model": self.model,
                "messages": api_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False
            }

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )

                response.raise_for_status()
                result = response.json()

                return {
                    "success": True,
                    "content": result["choices"][0]["message"]["content"],
                    "usage": result.get("usage", {}),
                    "model": self.model
                }

        except httpx.HTTPStatusError as e:
            logger.error(f"Ошибка HTTP при обращении к AI API: {e}")
            return {
                "success": False,
                "error": f"HTTP error: {e.response.status_code}",
                "content": "Извините, произошла ошибка при обработке запроса."
            }
        except Exception as e:
            logger.error(f"Общая ошибка AI сервиса: {e}")
            return {
                "success": False,
                "error": str(e),
                "content": "Извините, сервис временно недоступен."
            }

    async def evaluate_answer(
        self,
        question: str,
        user_answer: str,
        best_answer: str,
        criteria: List[str],
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Оценка ответа пользователя"""

        evaluation_prompt = f"""
Вы - эксперт по оценке ответов в системе обучения soft-skills.

Вопрос: {question}

Ответ пользователя: {user_answer}

Эталонный ответ: {best_answer}

Критерии оценки: {', '.join(criteria)}

Оцените ответ пользователя по каждому критерию по шкале от 0 до 5, где:
0 - полностью неудовлетворительно
1 - очень слабо
2 - слабо  
3 - удовлетворительно
4 - хорошо
5 - отлично

Верните результат в JSON формате:
{{
    "scores": {{
        "критерий1": оценка,
        "критерий2": оценка
    }},
    "total_score": средняя_оценка,
    "feedback": "подробная обратная связь",
    "strengths": ["сильная сторона 1", "сильная сторона 2"],
    "improvements": ["что улучшить 1", "что улучшить 2"]
}}
        """

        try:
            result = await self.generate_response(
                system_prompt="Вы - объективный эксперт по оценке коммуникативных навыков.",
                messages=[{"role": "user", "content": evaluation_prompt}],
                temperature=0.3
            )

            if result["success"]:
                # Попытка извлечь JSON из ответа
                content = result["content"]
                json_start = content.find('{')
                json_end = content.rfind('}') + 1

                if json_start != -1 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    evaluation_data = json.loads(json_str)
                    return {
                        "success": True,
                        "evaluation": evaluation_data
                    }

            return {
                "success": False,
                "error": "Не удалось получить корректную оценку"
            }

        except Exception as e:
            logger.error(f"Ошибка при оценке ответа: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# Singleton instance
ai_service = AIService()
