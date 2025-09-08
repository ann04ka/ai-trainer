# app/services/langflow_bootstrap.py
import os
import json
import logging
import aiohttp
from typing import Any, Dict

logger = logging.getLogger("uvicorn.error")

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://langflow:7860")
TARGET_NAME = os.getenv("LANGFLOW_FLOW_NAME", "AI Soft Skills Trainer Flow")
TARGET_ENDPOINT = os.getenv("LANGFLOW_ENDPOINT_NAME", "ai-trainer-flow")
LANGFLOW_API_KEY = os.getenv("LANGFLOW_API_KEY", None)  # если в Langflow включена аутентификация

# Встроенный JSON флоу (взято из training_flow.json)
FLOW_DATA: Dict[str, Any] = {
  "data": {
    "nodes": [
      {
        "width": 384,
        "height": 640,
        "id": "ChatInput-AXVnJ",
        "type": "genericNode",
        "position": {"x": 100,"y": 100},
        "data": {
          "type": "ChatInput",
          "node": {
            "template": {
              "input_value": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": True,"value": "","password": False,"name": "input_value","display_name": "Text","type": "str","info": "","list": False},
              "sender": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": "User","password": False,"name": "sender","display_name": "Sender Type","type": "str","info": "","list": False},
              "sender_name": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "User","password": False,"name": "sender_name","display_name": "Sender Name","type": "str","info": "","list": False},
              "session_id": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "","password": False,"name": "session_id","display_name": "Session ID","type": "str","info": "","list": False},
              "should_store_message": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": True,"password": False,"name": "should_store_message","display_name": "Store Messages","type": "bool","info": "","list": False}
            },
            "description": "Get chat inputs from the Playground.",
            "base_classes": ["Message"],
            "display_name": "Chat Input",
            "documentation": "",
            "custom_fields": {},
            "output_types": [],
            "pinned": False,
            "conditional_paths": [],
            "frozen": False,
            "outputs": [{"types": ["Message"],"selected": "Message","name": "message","display_name": "Message","method": "message_response"}],
            "field_order": [],
            "beta": False,
            "edited": False
          },
          "id": "ChatInput-AXVnJ",
          "value": None
        },
        "selected": False,
        "positionAbsolute": {"x": 100,"y": 100},
        "dragging": False
      },
      {
        "width": 384,"height": 331,"id": "SystemMessage-vfXhz","type": "genericNode","position": {"x": 300,"y": 100},
        "data": {
          "type": "SystemMessage",
          "node": {
            "template": {
              "template": {"dynamic": False,"required": True,"placeholder": "","show": True,"multiline": True,"value": "Вы — AI-коуч по развитию soft-skills. Ваша задача: вести диалоговую тренировку по сценарию, давать конструктивную обратную связь и задавать следующий вопрос, поддерживая вовлеченность. Отвечайте ясно, по делу и доброжелательно.","password": False,"name": "template","display_name": "Template","type": "str","info": "","list": False}
            },
            "description": "Create a system message.",
            "base_classes": ["Message","SystemMessage","BaseMessage"],
            "display_name": "System Message","documentation": "","custom_fields": {}, "output_types": [],
            "pinned": False,"conditional_paths": [], "frozen": False,
            "outputs": [{"types": ["Message"],"selected": "Message","name": "message","display_name": "Message","method": "build_message"}],
            "field_order": [],"beta": False,"edited": False
          },
          "id": "SystemMessage-vfXhz","value": None
        },
        "selected": False,"positionAbsolute": {"x": 300,"y": 100},"dragging": False
      },
      {
        "width": 384,"height": 622,"id": "ai_model","type": "genericNode","position": {"x": 520,"y": 100},
        "data": {
          "type": "ChatOpenAI",
          "node": {
            "template": {
              "callbacks": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"password": False,"name": "callbacks","display_name": "Callbacks","type": "langchain_core.callbacks.base.BaseCallbackHandler","info": "","list": True},
              "api_key": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "","password": True,"name": "api_key","display_name": "OpenAI API Key","type": "str","info": "","list": False},
              "model": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "deepseek-chat","password": False,"name": "model","display_name": "Model Name","type": "str","info": "","list": False,"options": ["deepseek-chat","gpt-4o-mini","gpt-4o"]},
              "temperature": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": 0.7,"password": False,"name": "temperature","display_name": "Temperature","type": "float","info": "","list": False},
              "max_tokens": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": 1500,"password": False,"name": "max_tokens","display_name": "Max Tokens","type": "int","info": "","list": False},
              "stream": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": False,"password": False,"name": "stream","display_name": "Stream","type": "bool","info": "","list": False}
            },
            "description": "OpenAI-compatible chat model (DeepSeek via OpenAI API).",
            "base_classes": ["ChatOpenAI","BaseChatModel","BaseLanguageModel","Runnable"],
            "display_name": "ChatOpenAI","documentation": "","custom_fields": {}, "output_types": [],
            "pinned": False,"conditional_paths": [],"frozen": False,
            "outputs": [{"types": ["ChatOpenAI"],"selected": "ChatOpenAI","name": "text","display_name": "Text","method": "text_response"}],
            "field_order": [],"beta": False,"edited": False
          },
          "id": "ai_model","value": None
        },
        "selected": False,"positionAbsolute": {"x": 520,"y": 100},"dragging": False
      },
      {
        "width": 384,"height": 621,"id": "ChatOutput-XkYtW","type": "genericNode","position": {"x": 760,"y": 100},
        "data": {
          "type": "ChatOutput",
          "node": {
            "template": {
              "input_value": {"dynamic": False,"required": True,"placeholder": "","show": True,"multiline": True,"value": "","password": False,"name": "input_value","display_name": "Text","type": "str","info": "","list": False},
              "sender": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": "AI Trainer","password": False,"name": "sender","display_name": "Sender Type","type": "str","info": "","list": False},
              "sender_name": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "AI Trainer","password": False,"name": "sender_name","display_name": "Sender Name","type": "str","info": "","list": False},
              "session_id": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": False,"value": "","password": False,"name": "session_id","display_name": "Session ID","type": "str","info": "","list": False},
              "data_template": {"dynamic": False,"required": False,"placeholder": "","show": True,"multiline": True,"value": "{text}","password": False,"name": "data_template","display_name": "Data Template","type": "str","info": "","list": False},
              "background_color": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": "","password": False,"name": "background_color","display_name": "Background Color","type": "str","info": "","list": False},
              "chat_icon": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": "","password": False,"name": "chat_icon","display_name": "Icon","type": "str","info": "","list": False},
              "text_color": {"dynamic": False,"required": False,"placeholder": "","show": False,"multiline": False,"value": "","password": False,"name": "text_color","display_name": "Text Color","type": "str","info": "","list": False}
            },
            "description": "Display a chat message in the Playground.",
            "base_classes": ["Message"],
            "display_name": "Chat Output","documentation": "","custom_fields": {}, "output_types": [],
            "pinned": False,"conditional_paths": [],"frozen": False,
            "outputs": [{"types": ["Message"],"selected": "Message","name": "message","display_name": "Message","method": "message_response"}],
            "field_order": [],"beta": False,"edited": False
          },
          "id": "ChatOutput-XkYtW","value": None
        },
        "selected": False,"positionAbsolute": {"x": 760,"y": 100},"dragging": False
      }
    ],
    "edges": [
      {
        "source": "ChatInput-AXVnJ",
        "sourceHandle": "{œid:ChatInput-AXVnJ,dataType:Message,id:message}",
        "target": "ai_model",
        "targetHandle": "{œbaseClasses:BaseChatModel,dataType:Message,id:input}",
        "data": {
          "targetHandle": {"dataType": "Message","id": "input","baseClasses": ["BaseChatModel"]},
          "sourceHandle": {"dataType": "Message","id": "message","baseClasses": ["Message"]}
        },
        "id": "reactflow__edge-ChatInput-AXVnJ{œid:ChatInput-AXVnJ,dataType:Message,id:message}-ai_model{œbaseClasses:BaseChatModel,dataType:Message,id:input}",
        "className": "stroke-foreground stroke-connection","animated": False
      },
      {
        "source": "SystemMessage-vfXhz",
        "sourceHandle": "{œid:SystemMessage-vfXhz,dataType:Message,id:message}",
        "target": "ai_model",
        "targetHandle": "{œbaseClasses:BaseChatModel,dataType:SystemMessage,id:system_message}",
        "data": {
          "targetHandle": {"dataType": "SystemMessage","id": "system_message","baseClasses": ["BaseChatModel"]},
          "sourceHandle": {"dataType": "Message","id": "message","baseClasses": ["Message"]}
        },
        "id": "reactflow__edge-SystemMessage-vfXhz{œid:SystemMessage-vfXhz,dataType:Message,id:message}-ai_model{œbaseClasses:BaseChatModel,dataType:SystemMessage,id:system_message}",
        "className": "stroke-foreground stroke-connection","animated": False
      },
      {
        "source": "ai_model",
        "sourceHandle": "{œid:ai_model,dataType:ChatOpenAI,id:text}",
        "target": "ChatOutput-XkYtW",
        "targetHandle": "{œbaseClasses:Message,dataType:str,id:input_value}",
        "data": {
          "targetHandle": {"dataType": "str","id": "input_value","baseClasses": ["Message"]},
          "sourceHandle": {"dataType": "ChatOpenAI","id": "text","baseClasses": ["ChatOpenAI"]}
        },
        "id": "reactflow__edge-ai_model{œid:ai_model,dataType:ChatOpenAI,id:text}-ChatOutput-XkYtW{œbaseClasses:Message,dataType:str,id:input_value}",
        "className": "stroke-foreground stroke-connection","animated": False
      }
    ],
    "viewport": {"x": 0,"y": 0,"zoom": 1}
  },
  "description": "Чат-поток для AI-тренировок soft-skills: ChatInput → SystemMessage → ChatOpenAI → ChatOutput",
  "name": "AI Soft Skills Trainer Flow",
  "last_tested_version": "1.0.18",
  "endpoint_name": "ai-trainer-flow"
}


async def ensure_flow_exists():
    headers = {"accept": "application/json", "Content-Type": "application/json"}
    if LANGFLOW_API_KEY:
        headers["x-api-key"] = LANGFLOW_API_KEY

    async with aiohttp.ClientSession() as s:
        # 1) Список флоу
        url_list = f"{LANGFLOW_URL}/api/v1/flows/?get_all=true&page=1&size=200"
        async with s.get(url_list, headers=headers) as r:
            try:
                all_flows = await r.json()
            except Exception:
                txt = await r.text()
                logger.error("List flows failed %s: %s", r.status, txt[:500])
                all_flows = []

        items = all_flows if isinstance(all_flows, list) else all_flows.get("items", [])
        found = next((f for f in items if f.get("name") == TARGET_NAME), None)
        if found:
            os.environ["LANGFLOW_FLOW_ID"] = found.get("id", TARGET_ENDPOINT)
            logger.info("Langflow flow exists: %s (%s)", found.get("id"), found.get("name"))
            return

        # 2) Создать флоу
        payload = {
            "name": TARGET_NAME,
            "description": "AI Soft Skills Trainer",
            "endpoint_name": TARGET_ENDPOINT,
            "data": FLOW_DATA["data"],
        }
        url_create = f"{LANGFLOW_URL}/api/v1/flows/"
        async with s.post(url_create, headers=headers, json=payload) as r2:
            try:
                js = await r2.json()
            except Exception:
                txt = await r2.text()
                logger.error("Create flow non-JSON %s: %s", r2.status, txt[:500])
                return
            if r2.status not in (200, 201):
                logger.error("Create flow failed %s: %s", r2.status, js)
                return
            flow_id = js.get("id")
            if not flow_id:
                logger.error("Create flow response without id: %s", js)
                return
            os.environ["LANGFLOW_FLOW_ID"] = flow_id
            logger.info("Langflow flow created: %s", flow_id)
