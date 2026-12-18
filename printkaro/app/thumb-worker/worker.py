import os, json, time
from datetime import datetime, timezone
from pathlib import Path
from contextlib import closing
import psycopg2
from PIL import Image
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[2]
load_dotenv(ROOT/'.env')
DATA=Path(os.getenv('DATA_DIR',str(ROOT/'data')))
def log(level,message,upload_id=None,**extra):
    event=dict(time=datetime.now(timezone.utc).isoformat(),level=level,service='thumb-worker',message=message,**extra)
    if upload_id: event['upload_id']=str(upload_id)
    print(json.dumps(event),flush=True)
def db():
    return psycopg2.connect(host=os.getenv('DB_HOST','localhost'),port=os.getenv('DB_PORT','5432'),dbname=os.getenv('DB_NAME','printkaro'),user=os.getenv('DB_USER','printkaro'),password=os.getenv('DB_PASSWORD'),connect_timeout=5)
def process():
    with closing(db()) as conn:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id FROM uploads WHERE status='pending' ORDER BY created_at")
            ids=cur.fetchall()
        for (uid,) in ids:
            start=time.monotonic(); target=DATA/'thumbs'/f'{uid}.jpg'; temp=target.with_suffix('.tmp')
            try:
                with conn, conn.cursor() as cur:
                    cur.execute("SELECT id FROM uploads WHERE id=%s AND status='pending' FOR UPDATE SKIP LOCKED",(uid,))
                    if not cur.fetchone(): continue
                    log('INFO','Processing image',uid)
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with Image.open(DATA/'uploads'/f'{uid}.jpg') as im:
                        im.resize((200,max(1,round(im.height*200/im.width))),Image.Resampling.LANCZOS).convert('RGB').save(temp,'JPEG')
                    temp.replace(target)
                    cur.execute("UPDATE uploads SET status='done',completed_at=NOW() WHERE id=%s",(uid,))
                log('INFO','Thumbnail created',uid,duration_ms=round((time.monotonic()-start)*1000,2))
            except Exception as e:
                log('ERROR',str(e),uid)
                temp.unlink(missing_ok=True)
if __name__=='__main__':
    log('INFO','Worker started')
    while True:
        try: process()
        except Exception as e: log('ERROR',str(e))
        time.sleep(5)
