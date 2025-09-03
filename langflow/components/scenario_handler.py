from langflow.custom import CustomComponent
from langflow.inputs import MessageTextInput, DataInput
from langflow.outputs import MessageTextOutput
from langflow.schema import Message
import json
import httpx
import os
from typing import Dict, Any, Optional

class ScenarioHandlerComponent(CustomComponent):
    display_name: str = "Scenario Handler"
    description: str = "Обработчик сценариев тренировки"

    inputs = [
        MessageTextInput(
            name="input_message",
            display_name="Input Message",
            info="Входящее сообщение от пользователя"
        ),
        DataInput(
            name="session_context",
            display_name="Session Context", 
            info="Контекст текущей сессии"
        )
    ]

    outputs = [
        MessageTextOutput(
            name="processed_message",
            display_name="Processed Message",
            info="Обработанное сообщение для AI модели"
        )
    ]

    def build(self, input_message: Message, session_context: Optional[Data] = None) -> Message:
        """Обработка входящего сообщения согласно сценарию"""

        try:
            # Базовая обработка сообщений
            message_text = input_message.text if hasattr(input_message, 'text') else str(input_message)

            # Простая передача сообщения для обработки AI
            return Message(text=message_text)

        except Exception as e:
            return Message(text=f"Ошибка обработки: {str(e)}")
