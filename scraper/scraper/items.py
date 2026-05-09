# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy

class JobItem(scrapy.Item):
    title = scrapy.Field()
    city = scrapy.Field()
    salary_raw = scrapy.Field()    # Оригінальна зарплата "100-130 PLN/h"
    salary_from = scrapy.Field()   # Від (місячна)
    salary_to = scrapy.Field()     # До (місячна)
    salary_avg = scrapy.Field()    # Середня (місячна)
    url = scrapy.Field()
    source = scrapy.Field()