import pymysql
import logging

logging.basicConfig(filename='scraper.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Database:
    def __init__(self, config):
        self.config = config
        self.connection = None

    def connect(self):
        try:
            self.connection = pymysql.connect(**self.config)
            logging.info("Connected to MySQL database.")
        except pymysql.Error as e:
            logging.error(f"Error connecting to MySQL: {e}")

    def create_table(self, table_name, columns):
        try:
            with self.connection.cursor() as cursor:
                columns_with_types = ', '.join([f"{col} VARCHAR(255)" for col in columns])
                cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (id INT AUTO_INCREMENT PRIMARY KEY, {columns_with_types})")
                self.connection.commit()
                logging.info(f"Table {table_name} created or already exists.")
        except pymysql.Error as e:
            logging.error(f"Error creating table {table_name}: {e}")

    def insert_data(self, table_name, data):
        try:
            with self.connection.cursor() as cursor:
                columns = ', '.join(data.keys())
                values = ', '.join(['%s'] * len(data))
                query = f"INSERT INTO {table_name} ({columns}) VALUES ({values})"
                cursor.execute(query, list(data.values()))
                self.connection.commit()
                logging.info(f"Data inserted into {table_name}.")
        except pymysql.Error as e:
            logging.error(f"Error inserting data into {table_name}: {e}")

    def fetch_data(self, table_name):
        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(f"SELECT * FROM {table_name}")
                data = cursor.fetchall()
                logging.info(f"Fetched data from {table_name}.")
                return data
        except pymysql.Error as e:
            logging.error(f"Error fetching data from {table_name}: {e}")
            return []

    def close(self):
        if self.connection:
            self.connection.close()
            logging.info("Database connection closed.")