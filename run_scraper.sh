#!/bin/bash

PROJECT_DIR="/Users/tetianabolyukh/Documents/job-market-analyzer"
LOG_FILE="$PROJECT_DIR/scraper.log"

echo "$(date): Starting scraper..." >> $LOG_FILE

# Запустити Docker якщо не запущений
cd "$PROJECT_DIR"
docker-compose up -d >> $LOG_FILE 2>&1

# Зачекати поки PostgreSQL запуститься
sleep 5

# Активувати середовище і запустити spider
source "$PROJECT_DIR/.venv/bin/activate"
cd "$PROJECT_DIR/scraper"
scrapy crawl justjoin >> $LOG_FILE 2>&1

echo "$(date): Scraper finished!" >> $LOG_FILE