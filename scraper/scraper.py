from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from concurrent.futures import ThreadPoolExecutor
from .database import Database
from .utils import validate_data
import logging
import time
import requests

logging.basicConfig(filename='scraper.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Scraper:
    def __init__(self, db):
        self.db = db
        self.driver = self.setup_driver()

    def setup_driver(self):
        # Set up Firefox options
        firefox_options = Options()
        firefox_options.add_argument('--headless')  # Run in headless mode

        # Set up GeckoDriver
        service = Service('/usr/local/bin/geckodriver', timeout=300)
        return webdriver.Firefox(service=service, options=firefox_options)

    def scrape_site(self, url, site_name):
        try:
            if not self.check_robots_txt(url):
                logging.warning(f"Scraping is disallowed by robots.txt for {site_name}")
                return []

            if site_name == 'newegg':
                return self.scrape_newegg(url)
            elif site_name == 'amazon':
                return self.scrape_amazon(url)
            elif site_name == 'bestbuy':
                return self.scrape_bestbuy(url)
        except Exception as e:
            logging.error(f"Error scraping {site_name}: {e}")
            return []

    def check_robots_txt(self, url):
        # Extract the base URL
        base_url = '/'.join(url.split('/')[:3])
        robots_url = f"{base_url}/robots.txt"

        try:
            response = requests.get(robots_url)
            if response.status_code == 200:
                robots_txt = response.text
                if "Disallow: /" in robots_txt:
                    return False  # Scraping is disallowed
                return True  # Scraping is allowed
            else:
                logging.warning(f"Could not fetch robots.txt for {base_url}")
                return True  # Assume scraping is allowed if robots.txt is inaccessible
        except Exception as e:
            logging.error(f"Error checking robots.txt for {base_url}: {e}")
            return True  # Assume scraping is allowed if there's an error

    def scrape_newegg(self, url):
        try:
            self.driver.get(url)
            time.sleep(5)  # Wait for the page to load
            products = self.driver.find_elements(By.CLASS_NAME, 'item-container')
            data = []
            for product in products:
                title = product.find_element(By.CLASS_NAME, 'item-title').text.strip()
                price = product.find_element(By.CLASS_NAME, 'price-current').text.strip()
                data.append({'title': title, 'price': price, 'site': 'newegg'})
            return data
        except Exception as e:
            logging.error(f"Error scraping Newegg: {e}")
            return []

    def scrape_amazon(self, url):
        try:
            self.driver.get(url)
            time.sleep(5)  # Wait for the page to load
            products = self.driver.find_elements(By.CSS_SELECTOR, 'div[data-component-type="s-search-result"]')
            data = []
            for product in products:
                title_elem = product.find_element(By.CSS_SELECTOR, 'span.a-size-medium')
                price_elem = product.find_element(By.CSS_SELECTOR, 'span.a-price-whole')
                if title_elem and price_elem:
                    title = title_elem.text.strip()
                    price = price_elem.text.strip()
                    data.append({'title': title, 'price': f"${price}", 'site': 'amazon'})
            return data
        except Exception as e:
            logging.error(f"Error scraping Amazon: {e}")
            return []

    def scrape_bestbuy(self, url):
        try:
            self.driver.get(url)
            time.sleep(5)  # Wait for the page to load
            products = self.driver.find_elements(By.CLASS_NAME, 'sku-item')
            data = []
            for product in products:
                title_elem = product.find_element(By.CSS_SELECTOR, 'h4.sku-title')
                price_elem = product.find_element(By.CSS_SELECTOR, 'div.priceView-hero-price span[aria-hidden="true"]')
                if title_elem and price_elem:
                    title = title_elem.text.strip()
                    price = price_elem.text.strip()
                    data.append({'title': title, 'price': price, 'site': 'bestbuy'})
            return data
        except Exception as e:
            logging.error(f"Error scraping Best Buy: {e}")
            return []

    def run(self, sites):
        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.scrape_site, url, site_name) for site_name, url in sites.items()]
            for future in futures:
                data = future.result()
                if data:
                    table_name = 'cpus'  # Dynamically determine table name
                    self.db.create_table(table_name, data[0].keys())
                    for item in data:
                        if validate_data(item):
                            self.db.insert_data(table_name, item)

    def close(self):
        self.driver.quit()