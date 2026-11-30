# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy

class JobItem(scrapy.Item):
    title = scrapy.Field()
    city = scrapy.Field()
    salary_raw = scrapy.Field()    
    salary_from = scrapy.Field()   
    salary_to = scrapy.Field()    
    salary_avg = scrapy.Field()    
    url = scrapy.Field()
    source = scrapy.Field()
    experience = scrapy.Field()