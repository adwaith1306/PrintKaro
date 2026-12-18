import os, json, uuid
from datetime import datetime, timezone
from pathlib import Path
from contextlib import closing
import psycopg2
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_file, render_template
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / '.env')
DATA = Path(os.getenv('DATA_DIR', str(ROOT / 'data')))
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

def log(level, message, upload_id=None):
    event = dict(time=datetime.now(timezone.utc).isoformat(), level=level, service='upload-api', message=message)
    if upload_id: event['upload_id'] = str(upload_id)
    print(json.dumps(event), flush=True)

def db():
    return psycopg2.connect(host=os.getenv('DB_HOST','localhost'), port=os.getenv('DB_PORT','5432'), dbname=os.getenv('DB_NAME','printkaro'), user=os.getenv('DB_USER','printkaro'), password=os.getenv('DB_PASSWORD'), connect_timeout=5)

@app.get('/')
def home(): return render_template('index.html')

@app.get('/healthz')
def health(): return jsonify(status='healthy')

@app.post('/uploads')
@app.post('/api/uploads')
def upload():
    f = request.files.get('file')
    if not f: return jsonify(error='Choose an image'), 400
    uid = str(uuid.uuid4()); path = DATA / 'uploads' / (uid + '.jpg')
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(f) as im:
            ImageOps.exif_transpose(im).convert('RGB').save(path, 'JPEG')
    except (UnidentifiedImageError, Image.DecompressionBombError, ValueError) as e:
        log('ERROR', str(e), uid); return jsonify(error='Invalid image'), 400
    except Exception as e:
        log('ERROR', str(e), uid); return jsonify(error='Could not save image'), 500
    try:
        with closing(db()) as conn, conn, conn.cursor() as cur:
            cur.execute('INSERT INTO uploads (id,status) VALUES (%s,%s)', (uid,'pending'))
        log('INFO','Image saved',uid)
        return jsonify(id=uid,status='pending'),201
    except Exception as e:
        log('ERROR',str(e),uid); return jsonify(error='Database unavailable'),503

@app.get('/uploads/<uuid:uid>')
@app.get('/api/uploads/<uuid:uid>')
def status(uid):
    try:
        with closing(db()) as conn, conn, conn.cursor() as cur:
            cur.execute('SELECT status FROM uploads WHERE id=%s',(str(uid),)); row=cur.fetchone()
        log('INFO','Status requested',uid)
        return (jsonify(id=str(uid),status=row[0]) if row else (jsonify(error='Upload not found'),404))
    except Exception as e:
        log('ERROR',str(e),uid); return jsonify(error='Database unavailable'),503

@app.get('/uploads/<uuid:uid>/thumb')
@app.get('/api/uploads/<uuid:uid>/thumb')
def thumb(uid):
    path=DATA/'thumbs'/(str(uid)+'.jpg')
    if not path.is_file():
        log('WARNING','Thumbnail not ready',uid); return jsonify(error='Thumbnail not ready'),404
    log('INFO','Thumbnail served',uid); return send_file(path,mimetype='image/jpeg')

if __name__=='__main__': app.run(host='127.0.0.1',port=5000)
