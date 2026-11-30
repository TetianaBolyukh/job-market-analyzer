#!/bin/bash
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
PROJECT_DIR="/Users/tetianabolyukh/Library/CloudStorage/OneDrive-uek.krakow.pl/Dokumenty/job-market-analyzer"
LOG_FILE="$PROJECT_DIR/scraper.log"

echo "$(date): Starting scraper..." >> $LOG_FILE

cd "$PROJECT_DIR"
docker-compose up -d >> $LOG_FILE 2>&1

sleep 5

source "$PROJECT_DIR/.venv/bin/activate"
cd "$PROJECT_DIR/scraper"
scrapy crawl justjoin >> $LOG_FILE 2>&1

echo "$(date): Scraper finished!" >> $LOG_FILE