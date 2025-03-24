from flask import Flask, render_template
from scraper.database import Database
from config import DATABASE_CONFIG

app = Flask(__name__)

@app.route('/')
def index():
    db = Database(DATABASE_CONFIG)
    db.connect()
    data = db.fetch_data('cpus')  # Fetch data from the 'cpus' table
    db.close()
    return render_template('index.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)