from flask import Flask, render_template, jsonify
from threading import Thread, Lock
from datetime import datetime
from scraper.database import Database
from scraper.scraper import Scraper
from config import DATABASE_CONFIG, SITES

app = Flask(
    __name__,
    template_folder='site',
    static_folder='site',
    static_url_path='/static'
)

_status_lock = Lock()
_scrape_status = {
    'running': False,
    'last_run': None,
    'last_error': None
}


def _set_status(running: bool = None, last_error: str = None, just_finished: bool = False):
    with _status_lock:
        if running is not None:
            _scrape_status['running'] = running
        if last_error is not None:
            _scrape_status['last_error'] = last_error
        if just_finished:
            _scrape_status['last_run'] = datetime.utcnow().isoformat() + 'Z'


def _run_scrape_job():
    _set_status(running=True, last_error=None)
    db = Database(DATABASE_CONFIG)
    try:
        db.connect()
        scraper = Scraper(db)
        scraper.run(SITES)
        scraper.close()
        _set_status(just_finished=True)
    except Exception as exc:
        _set_status(last_error=str(exc), just_finished=True)
    finally:
        db.close()
        _set_status(running=False)


@app.route('/')
def index():
    data = []
    db = Database(DATABASE_CONFIG)
    try:
        db.connect()
        data = db.fetch_data('cpus')
    except Exception:
        data = []
    finally:
        db.close()
    return render_template('index.html', data=data)


@app.route('/api/data')
def api_data():
    db = Database(DATABASE_CONFIG)
    try:
        db.connect()
        rows = db.fetch_data('cpus')
        return jsonify({'ok': True, 'data': rows})
    except Exception as exc:
        return jsonify({'ok': False, 'error': str(exc), 'data': []}), 500
    finally:
        db.close()


@app.route('/api/status')
def api_status():
    with _status_lock:
        return jsonify(_scrape_status)


@app.route('/scrape', methods=['POST'])
def trigger_scrape():
    with _status_lock:
        if _scrape_status['running']:
            return jsonify({'ok': False, 'message': 'Scrape already running'}), 409
        _scrape_status['running'] = True
        _scrape_status['last_error'] = None
    thread = Thread(target=_run_scrape_job, daemon=True)
    thread.start()
    return jsonify({'ok': True, 'message': 'Scrape started'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')