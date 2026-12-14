import httpx
from core.config import settings
from core.logger import logger

async def yandex_ai_bot(prompt: str, system_prompt: str) -> str:
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

    headers = {
        "Authorization": f"Api-Key {settings.YANDEX_API_KEY}",
        "Content-Type": "application/json",
    }

    data = {
        "modelUri": f"gpt://{settings.YANDEX_FOLDER_ID}/{settings.YANDEX_MODEL}",
        "completionOptions": {
            "stream": False,
            "temperature": 0.7,
            "maxTokens": 1000,
        },
        "messages": [],
    }

    if system_prompt:
        data["messages"].append({
            "role": "system",
            "text": system_prompt,
        })

    data["messages"].append({
        "role": "user",
        "text": prompt,
    })

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, headers=headers, json=data)
            response.raise_for_status()

            result = response.json()
            answer = result["result"]["alternatives"][0]["message"]["text"]

            logger.info(f"Yandex ответил {answer[:50]}...")
            return answer

    except httpx.TimeoutException:
        logger.warning("⏰ Таймаут при запросе к YandexGPT")
        return "Извините, сервис временно недоступен. Попробуйте позже."

    except Exception as e:
        logger.error(f"❌ Ошибка YandexGPT: {e}")
        return "Произошла ошибка при обращении к ИИ. Попробуйте позже."
            
