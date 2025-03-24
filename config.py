import pymysql


DATABASE_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'semeiseatiel',
    'database': 'pc_parts',
    'cursorclass': pymysql.cursors.DictCursor
}

SITES = {
    'newegg': 'https://www.newegg.com/Processors-Desktops/SubCategory/ID-343',
    'amazon': 'https://www.amazon.com/s?k=cpu',
    'bestbuy': 'https://www.bestbuy.com/site/computer-cards-components/computer-processors/abcat0507010.c?id=abcat0507010'
}

LOG_FILE = 'scraper.log'