import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("--- [검증] 내 API 키로 호출 가능한 모델 ID 목록 ---")
try:
    # 속성명을 직접 참조하지 않고 객체 전체를 출력하거나 name만 가져옵니다.
    for model in client.models.list():
        print(f"사용 가능 모델명: {model.name}")
except Exception as e:
    print(f"목록 가져오기 실패: {e}")
