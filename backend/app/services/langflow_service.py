import httpx
import json
import os
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class LangflowService:
    def __init__(self):
        self.base_url = os.getenv("LANGFLOW_URL", "http://localhost:7860")
        self.flow_id = os.getenv("LANGFLOW_FLOW_ID", "training_flow")

    async def start_training_session(self, user_data: Dict, scenario_data: Dict) -> Dict[str, Any]:
        """Инициализация новой тренировочной сессии"""
        try:
            payload = {
                "input_value": json.dumps({
                    "action": "start_session",
                    "user_data": user_data,
                    "scenario_data": scenario_data
                }),
                "output_type": "chat",
                "input_type": "chat",
                "tweaks": {
                    "system_message": self._build_system_prompt(scenario_data),
                    "tone": scenario_data.get("tone", "neutral"),
                    "evaluation_type": scenario_data.get("evaluation_type", "both")
                }
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/run/{self.flow_id}",
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Ошибка при старте сессии в Langflow: {e}")
            raise

    async def process_user_message(self, session_id: str, message: str, context: Dict) -> Dict[str, Any]:
        """Обработка сообщения пользователя"""
        try:
            payload = {
                "input_value": json.dumps({
                    "action": "process_message",
                    "session_id": session_id,
                    "message": message,
                    "context": context
                }),
                "session_id": session_id,
                "output_type": "chat",
                "input_type": "chat"
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/run/{self.flow_id}",
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения в Langflow: {e}")
            raise

    def _build_system_prompt(self, scenario_data: Dict) -> str:
        """Построение системного промпта для AI-агента"""
        tone_mapping = {
            "мягкий": "дружелюбном и поддерживающем",
            "строгий": "строгом и требовательном",
            "нейтральный": "нейтральном и профессиональном"
        }

        tone_description = tone_mapping.get(scenario_data.get("tone", "нейтральный"), "нейтральном")

        system_prompt = f"""
Твоя роль - коуч по развитию soft-skills в учебной симуляции.
Твоя цель – провести тренировку по заданному сценарию "{scenario_data.get('name', 'Тренировка')}".

Твои задачи:
- Задавать вопросы по указанному сценарию в логической последовательности
- Оценивать ответы пользователя по указанным критериям
- Предоставлять подсказки по запросам пользователя
- Давать конструктивную обратную связь и рекомендации по результатам тренировки

Веди диалог в {tone_description} тоне.
Тип оценки: {scenario_data.get('evaluation_type', 'both')}

Правила диалога:
- Не перебивай, если участник еще не завершил реплику
- Придерживайся сценария, но допускай естественные отклонения в диалоге
- При оценке сравнивай ответ пользователя с лучшим ответом из сценария
- Давай конкретные и персонализированные рекомендации
- Поддерживай мотивацию участника на протяжении всей тренировки

Описание сценария: {scenario_data.get('description', '')}
        """

        return system_prompt.strip()

# Singleton instance
langflow_service = LangflowService()
