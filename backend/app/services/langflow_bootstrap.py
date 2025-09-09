# app/services/langflow_bootstrap.py

import os
import json
import logging
from pathlib import Path
import aiohttp

logger = logging.getLogger("uvicorn.error")

LANGFLOW_URL = os.getenv("LANGFLOW_URL", "http://langflow:7860")
LANGFLOW_API_KEY = os.getenv("LANGFLOW_API_KEY", None)
TARGET_NAME = os.getenv("LANGFLOW_FLOW_NAME", "AI Soft Skills Trainer Flow")
TARGET_ENDPOINT = os.getenv("LANGFLOW_ENDPOINT_NAME", "ai-trainer-flow")

def load_flow_from_file():
    flow_file = Path(__file__).parent.parent / "langflow" / "flows" / "training_flow.json"
    if flow_file.exists():
        with open(flow_file, "r", encoding="utf-8") as f:
            return json.load(f)
    logger.error(f"Flow file not found: {flow_file}")
    return None

async def ensure_flow_exists():
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
    }
    if LANGFLOW_API_KEY:
        headers["x-api-key"] = LANGFLOW_API_KEY

    async with aiohttp.ClientSession() as session:
        url_list = f"{LANGFLOW_URL}/api/v1/flows/?get_all=true&page=1&size=200"
        try:
            async with session.get(url_list, headers=headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    items = data.get("items", []) if isinstance(data, dict) else data
                    found = next((f for f in items if f.get("name") == TARGET_NAME), None)
                    if found:
                        flow_id = found.get("id", TARGET_ENDPOINT)
                        os.environ["LANGFLOW_FLOW_ID"] = flow_id
                        logger.info(f"Langflow flow exists: {flow_id}")
                        return
                else:
                    text = await resp.text()
                    logger.error(f"List flows failed {resp.status}: {text[:500]}")
        except Exception as e:
            logger.error(f"Error fetching flows list: {e}")

        flow_data = load_flow_from_file()
        if not flow_data:
            logger.error("Cannot create flow: flow data not available")
            return

        payload = {
            "name": TARGET_NAME,
            "description": "AI Soft Skills Trainer",
            "endpoint_name": TARGET_ENDPOINT,
            "data": flow_data["data"],
        }
        url_create = f"{LANGFLOW_URL}/api/v1/flows/"
        try:
            async with session.post(url_create, headers=headers, json=payload) as resp2:
                if resp2.status in (200, 201):
                    js = await resp2.json()
                    flow_id = js.get("id")
                    if flow_id:
                        os.environ["LANGFLOW_FLOW_ID"] = flow_id
                        logger.info(f"Langflow flow created: {flow_id}")
                    else:
                        logger.error(f"Create flow response without id: {js}")
                else:
                    text = await resp2.text()
                    logger.error(f"Create flow failed {resp2.status}: {text[:500]}")
        except Exception as e:
            logger.error(f"Error creating flow: {e}")
