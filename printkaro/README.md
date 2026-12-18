# PrintKaro — local application

Windows PowerShell: open this folder in VS Code. Start Docker Desktop (only PostgreSQL runs in Docker at this stage).

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r app/upload-api/requirements.txt
Copy-Item .env.example .env
```
Edit DB_PASSWORD in .env to a local password. Run these commands from the project root:

```powershell
$pw = (Get-Content .env | Where-Object { $_ -like 'DB_PASSWORD=*' }) -replace '^DB_PASSWORD=', ''
docker run -d --name printkaro-db -p 127.0.0.1:5432:5432 -e POSTGRES_USER=printkaro -e "POSTGRES_PASSWORD=$pw" -e POSTGRES_DB=printkaro -v printkaro-db:/var/lib/postgresql/data postgres:16
```
Check readiness with `docker exec printkaro-db pg_isready -U printkaro -d printkaro` and repeat until accepting connections.

```powershell
docker cp database/init.sql printkaro-db:/tmp/init.sql
docker exec printkaro-db psql -U printkaro -d printkaro -f /tmp/init.sql
python app/upload-api/app.py
```
In a second terminal from the root:

```powershell
.\venv\Scripts\Activate.ps1
python app/thumb-worker/worker.py
```
Open http://localhost:5000 and upload a photo. The worker polls every five seconds. Images are stored in data/uploads and data/thumbs. To run tests in a third terminal, activate the venv, then `cd app/upload-api` and `python -m pytest tests -v`.

For later sessions, use `docker start printkaro-db` rather than creating it again. This is a local preview application, not a public production service. Print ordering, authentication, AWS infrastructure, application Dockerfiles and CI/CD are outside this phase. For future containers set DATA_DIR=/data and use gunicorn bound to 0.0.0.0. The API supports both /uploads and /api/uploads paths. No real credentials are included.
