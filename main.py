from scraper.database import Database
from scraper.scraper import Scraper
from config import DATABASE_CONFIG, SITES

if __name__ == '__main__':
    db = Database(DATABASE_CONFIG)
    db.connect()

    scraper = Scraper(db)
    scraper.run(SITES)

    db.close()