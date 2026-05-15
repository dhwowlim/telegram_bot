import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("--- 현재 내 API 키로 접근 가능한 모델 목록 ---")
try:
    # 내 키로 접근 가능한 모든 모델 리스트 출력
    for model in client.models.list():
        print(f"모델명: {model.name} | 지원기능: {model.supported_methods}")
except Exception as e:
    print(f"목록 가져오기 실패: {e}")
