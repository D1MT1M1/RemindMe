import asyncio
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.cron import CronTrigger

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("Не найден BOT_TOKEN в Secrets")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

jobstores = {'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')}
scheduler = AsyncIOScheduler(jobstores=jobstores, timezone="Europe/Moscow")

async def send_reminder(user_id: int, text: str):
    try:
        await bot.send_message(user_id, f"🔔 Напоминание:\n\n{text}")
    except Exception as e:
        logging.error(f"Ошибка отправки: {e}")

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я бот для напоминаний.\n\n"
        "Команды:\n"
        "/remind ГГГГ-ММ-ДД ЧЧ:ММ Текст — разовое\n"
        "/daily ЧЧ:ММ Текст — ежедневное\n"
        "/list — активные задачи"
    )

@dp.message(Command("remind"))
async def cmd_remind(message: types.Message):
    try:
        parts = message.text.split(maxsplit=3)
        remind_time = datetime.strptime(f"{parts[1]} {parts[2]}", "%Y-%m-%d %H:%M")
        scheduler.add_job(
            send_reminder,
            trigger='date',
            run_date=remind_time,
            kwargs={'user_id': message.from_user.id, 'text': parts[3]}
        )
        await message.answer(f"✅ Напоминание установлено на {remind_time}")
    except Exception:
        await message.answer("❌ Формат: /remind ГГГГ-ММ-ДД ЧЧ:ММ Текст")

@dp.message(Command("daily"))
async def cmd_daily(message: types.Message):
    try:
        parts = message.text.split(maxsplit=2)
        hour, minute = map(int, parts[1].split(':'))
        job_id = f"daily_{message.from_user.id}_{hour}_{minute}_{parts[2][:5]}"
        scheduler.add_job(
            send_reminder,
            trigger=CronTrigger(hour=hour, minute=minute),
            kwargs={'user_id': message.from_user.id, 'text': parts[2]},
            id=job_id,
            replace_existing=True
        )
        await message.answer(f"✅ Ежедневное напоминание на {parts[1]}")
    except Exception:
        await message.answer("❌ Формат: /daily ЧЧ:ММ Текст")

@dp.message(Command("list"))
async def cmd_list(message: types.Message):
    jobs = scheduler.get_jobs()
    user_jobs = [job for job in jobs if job.kwargs.get('user_id') == message.from_user.id]
    if not user_jobs:
        await message.answer("У тебя нет активных напоминаний.")
        return
    res = "Твои напоминания:\n\n"
    for job in user_jobs:
        next_run = job.next_run_time.strftime("%Y-%m-%d %H:%M") if job.next_run_time else "—"
        res += f"🔹 {job.kwargs.get('text', '')}\n⏳ Следующее: {next_run}\n\n"
    await message.answer(res)

async def main():
    scheduler.start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, handle_signals=False)