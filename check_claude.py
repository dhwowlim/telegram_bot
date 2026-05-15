import os
import asyncio
from dotenv import load_dotenv
from anthropic import AsyncAnthropic

load_dotenv()
client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

async def list_models():
    print("--- [검증] 내 Claude API 키로 접근 가능한 모델 ---")
    try:
        # Anthropic 모델 리스트 가져오기
        async for model in client.models.list(limit=20):
            print(f"모델 ID: {model.id} | 이름: {model.display_name}")
    except Exception as e:
        print(f"❌ 목록 가져오기 실패: {e}")

if __name__ == "__main__":
    asyncio.run(list_models())
