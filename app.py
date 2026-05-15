import os
from dotenv import load_dotenv
from google import genai  # 최신 임포트 방식

# 1. 설정 로드
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# 2. 최신 클라이언트 생성 (이 방식이 v1beta 이슈를 방지합니다)
client = genai.Client(api_key=api_key)

def generate_text():
    try:
        # 3. 최신 호출 방식 (generate_content 사용)
        response = client.models.generate_content(
            model="gemini-1.5-flash", 
            contents="인공지능 비서로서 짧게 인사해줘."
        )
        
        print("-" * 30)
        print(f"답변: {response.text}")
        print("-" * 30)
        
    except Exception as e:
        # 에러 발생 시 상세 정보 출력
        print(f"에러가 발생했습니다: {e}")

if __name__ == "__main__":
    generate_text()