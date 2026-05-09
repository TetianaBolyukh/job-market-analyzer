# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
# from itemadapter import ItemAdapter


import psycopg2
import re


def normalize_salary(salary_str):
    """Convert all salaries to monthly PLN"""
    if not salary_str or salary_str == "No salary info":
        return None, None, None

    # Витягуємо всі числа з рядка
    numbers = re.findall(r'\d[\d\s]+', salary_str)
    numbers = [int(n.replace(' ', '')) for n in numbers if n.strip()]

    if len(numbers) < 2:
        return None, None, None

    salary_from, salary_to = numbers[0], numbers[1]

    # Якщо погодинна — конвертуємо в місячну (160 год/місяць)
    if 'PLN/h' in salary_str:
        salary_from = salary_from * 160
        salary_to = salary_to * 160

    salary_avg = (salary_from + salary_to) // 2

    return salary_from, salary_to, salary_avg


class JobPipeline:

    def open_spider(self, spider):
        """Підключення до БД коли spider стартує"""
        self.conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="jobmarket",
            user="admin",
            password="password123"
        )
        self.cursor = self.conn.cursor()

        # Додати нові колонки якщо не існують
        self.cursor.execute("""
            ALTER TABLE jobs 
            ADD COLUMN IF NOT EXISTS salary_from INTEGER,
            ADD COLUMN IF NOT EXISTS salary_to INTEGER,
            ADD COLUMN IF NOT EXISTS salary_avg INTEGER;
        """)
        self.conn.commit()
        spider.logger.info("Pipeline: Connected to PostgreSQL")

    def close_spider(self, spider):
        """Закрити підключення коли spider завершує роботу"""
        self.conn.commit()
        self.cursor.close()
        self.conn.close()
        spider.logger.info("Pipeline: Disconnected from PostgreSQL")

    def process_item(self, item, spider):
        """Обробка кожної вакансії"""

        # Уніфікуємо зарплату
        salary_from, salary_to, salary_avg = normalize_salary(
            item.get('salary_raw', '')
        )

        # Зберігаємо в БД
        try:
            self.cursor.execute("""
                INSERT INTO jobs 
                    (title, city, salary, salary_from, salary_to, salary_avg, url, source)
                VALUES 
                    (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO UPDATE SET
                    salary_from = EXCLUDED.salary_from,
                    salary_to = EXCLUDED.salary_to,
                    salary_avg = EXCLUDED.salary_avg;
            """, (
                item.get('title'),
                item.get('city'),
                item.get('salary_raw'),
                salary_from,
                salary_to,
                salary_avg,
                item.get('url'),
                item.get('source'),
            ))
            self.conn.commit()

        except Exception as e:
            spider.logger.error(f"Pipeline error: {e}")
            self.conn.rollback()

        return item