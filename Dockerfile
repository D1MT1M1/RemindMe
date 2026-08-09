# Используем легкий образ Python
FROM python:3.10-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем зависимости и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все остальные файлы проекта
COPY . .

# Даем права на запись в папку (важно для создания файла SQLite)
RUN chmod 777 /app

# Команда для запуска
CMD ["python", "bot.py"]