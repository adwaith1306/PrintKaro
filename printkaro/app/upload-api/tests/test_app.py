from app import app

def test_health():
    assert app.test_client().get('/healthz').json == {'status':'healthy'}

def test_missing_file():
    assert app.test_client().post('/uploads').status_code == 400

def test_home():
    assert app.test_client().get('/').status_code == 200
