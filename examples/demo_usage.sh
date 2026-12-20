#!/usr/bin/env bash
# Примеры запуска habit-cli

# 1. Фильтрация: серия >= 5, категория "здоровье"
python main.py -i data/input.json --mode process --min-streak 5 --category здоровье -o data/output.json

# 2. Фильтрация: только выполненные сегодня
python main.py -i data/input.json --mode process --done -o data/output.json

# 3. Анализ по категориям
python main.py -i data/input.json --mode analyze

# 4. Статистика с подробными логами
python main.py -i data/input.json --mode stats -v