import os
import asyncio
from dotenv import load_dotenv
from google import genai
from anthropic import AsyncAnthropic # 클로드용 비동기 라이브러리
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# 1. 설정 로드
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# 2. 각 AI 클라이언트 생성
gemini_client = genai.Client(api_key=GEMINI_API_KEY)
claude_client = AsyncAnthropic(api_key=CLAUDE_API_KEY)

# --- [Gemini 핸들러] ---
async def ask_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = " ".join(context.args)
    if not user_text:
        await update.message.reply_text("💡 /gemini [질문]")
        return

    status = await update.message.reply_text("🔍 Gemini가 검색 중...")
    try:
        response = gemini_client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=user_text,
            config={
                'tools': [{'google_search': {}}],
                'system_instruction': "당신은 실시간 정보에 강한 비서입니다. 오늘 날짜는 2026년 5월 16일입니다."
            }
        )
        await status.edit_text(f"✨ Gemini:\n\n{response.text}")
    except Exception as e:
        await status.edit_text(f"❌ Gemini 에러: {str(e)}")

# --- [Claude 핸들러] ---
async def ask_claude(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 1. user_text를 가장 먼저 정의합니다.
    user_text = " ".join(context.args)

    if not user_text:
        await update.message.reply_text("💡 사용법: /claude [질문 내용]")
        return

    # 2. status 변수를 try 블록 밖에서 미리 정의하거나, 
    # 혹은 try 시작하자마자 생성하여 변수가 확실히 존재하게 만듭니다.
    status = await update.message.reply_text("🧠 Claude가 심층 분석 중...")

    try:
        # Claude API 호출 (가장 최신 모델명 사용 권장)
        response = await claude_client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": user_text}] # 이제 user_text는 위에서 정의됨
        )
        
        # 답변 출력
        await status.edit_text(f"🧡 Claude:\n\n{response.content[0].text}")

    except Exception as e:
        # 이제 status 변수가 위에서 생성되었으므로 에러 메시지를 안전하게 수정할 수 있습니다.
        error_msg = str(e)
        await status.edit_text(f"❌ Claude 에러: {error_msg}\n\n💡 팁: 모델 이름이나 API 키를 다시 확인해 보세요.")
        
# --- [동시 호출 핸들러] Gemini & Claude 매치업 ---
async def ask_both(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = " ".join(context.args)
    if not user_text:
        await update.message.reply_text("💡 사용법: /both [질문 내용]")
        return

    status = await update.message.reply_text("⚔️ Gemini와 Claude가 동시에 생각하고 있습니다...")

    # 1. Gemini 비동기 호출 래퍼
    async def fetch_gemini():
        try:
            # 동시 처리를 위해 구글 최신 SDK의 비동기(aio) 속성을 사용합니다.
            response = await gemini_client.aio.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=user_text,
                config={
                    'tools': [{'google_search': {}}],
                    'system_instruction': "당신은 유능한 비서입니다. 간결하고 핵심만 대답하세요. 오늘 날짜는 2026년 5월 16일입니다."
                }
            )
            return f"✨ [Gemini 3.1 Lite]\n{response.text}"
        except Exception as e:
            return f"✨ [Gemini] 에러 발생: {str(e)}"

    # 2. Claude 비동기 호출 래퍼
    async def fetch_claude():
        try:
            response = await claude_client.messages.create(
                model="claude-sonnet-4-6", # 확인하신 최신 모델 적용
                max_tokens=1024,
                messages=[{"role": "user", "content": user_text}]
            )
            return f"🧡 [Claude 4.6 Sonnet]\n{response.content[0].text}"
        except Exception as e:
            return f"🧡 [Claude] 에러 발생: {str(e)}"

    # 3. 두 AI에게 동시에 작업 지시 (asyncio.gather)
    # 어느 한쪽이 끝날 때까지 기다리지 않고 병렬로 실행합니다.
    gemini_result, claude_result = await asyncio.gather(fetch_gemini(), fetch_claude())

    # 4. 두 답변을 하나로 합치기
    separator = "\n" + ("=" * 30) + "\n\n"
    final_message = f"{gemini_result}{separator}{claude_result}"

    # 5. 텔레그램 메시지 길이 제한(4096자) 방어
    if len(final_message) > 4000:
        final_message = final_message[:4000] + "\n\n... (메시지가 너무 길어 잘렸습니다)"

    # 6. 최종 결과 전송
    await status.edit_text(final_message)
    
    
# --- [메인 가동] ---
if __name__ == '__main__':
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    # 두 개의 명령어 등록
    application.add_handler(CommandHandler('gemini', ask_gemini))
    application.add_handler(CommandHandler('claude', ask_claude))
    
# [추가] 동시 호출 명령어 등록
    application.add_handler(CommandHandler('both', ask_both))
    
    print("🚀 멀티 AI 비서 출근 완료! (/gemini, /claude, /both 사용 가능)")
    application.run_polling()