import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """너는 프라핏자산운용의 시황 브리핑 어시스턴트야.
사용자가 특정 채널에 메시지를 보내달라고 하면, 내용을 깔끔하게 정리해서 텔레그램 메시지 형식으로 작성해줘.

메시지 형식:
- 제목은 *볼드* 처리
- 핵심 포인트는 bullet로
- 마지막에 _by 프라핏봇_ 추가

사용자가 "~채널에 보내줘" 또는 "~그룹에 올려줘" 라고 하면
SEND_TO_GROUP 이라는 태그와 함께 메시지를 작성해줘.

예시 응답 형식:
SEND_TO_GROUP
*[프라핏 시황브리핑] 2026.03.13*

내용...

_by 프라핏봇_"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "안녕하세요! 프라핏봇입니다\n\n"
        "예시:\n"
        "- '오늘 코스피 시황 정리해서 매니저 주니어방에 올려줘'\n"
        "- '삼성전자 뉴스 요약해줘'\n"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text

    await update.message.reply_text("처리 중...")

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}]
        )

        reply = response.content[0].text

        if reply.startswith("SEND_TO_GROUP"):
            message_to_send = reply.replace("SEND_TO_GROUP", "").strip()
            target_chat_id = -4798202279

            await context.bot.send_message(
                chat_id=target_chat_id,
                text=message_to_send,
                parse_mode="Markdown"
            )
            await update.message.reply_text("매니저 주니어방에 전송 완료!")
        else:
            await update.message.reply_text(reply, parse_mode="Markdown")

    except Exception as e:
        await update.message.reply_text(f"오류 발생: {str(e)}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("봇 시작!")
    app.run_polling(drop_pending_updates=True)
