import asyncio
import threading
import gradio as gr
from bot import main as run_bot

# Запускаем асинхронного бота в отдельном фоновом потоке
def start_bot_thread():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_bot())

threading.Thread(target=start_bot_thread, daemon=True).start()

# Веб-интерфейс Gradio (удовлетворяет требованиям Hugging Face)
with gr.Blocks() as demo:
    gr.Markdown("# 🔔 Telegram Reminder Bot")
    gr.Markdown("Статус: **Бот активен и обрабатывает напоминания в фоновом режиме.**")

if __name__ == "__main__":
    demo.launch()