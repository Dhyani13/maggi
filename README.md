# Hostel Trader

Built in under 1 hour, heavily using gemini-cli. The aim was to learn prompt engineering by shipping a real, working app fast.

## What it does
- JWT auth (register/login)
- Create/manage product listings
- Browse, Buy Now with delivery address
- Barter: create requests, incoming/outgoing views, accept/reject
- After acceptance, buyer submits address for delivery
- Notifications:
  - Seller notified on direct purchases
  - Buyer notified when barter is accepted
- Mobile-friendly UI using Tailwind CDN

## Stack
- FastAPI, Uvicorn, Motor (MongoDB), python-jose, passlib
- MongoDB Atlas (or any MongoDB)
- Static HTML/CSS/JS

## Structure
- `main.py` – app init, CORS, static
- `routes.py` – REST API under `/api/*`
- `database.py` – Mongo connection + queries
- `models.py` – Pydantic models
- `websites/` – frontend pages and JS
- `config.json` – secrets and DB settings

## Setup (local)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Configure `config.json`:
```json
{
  "SECRET_KEY": "change_me",
  "ALGORITHM": "HS256",
  "ACCESS_TOKEN_EXPIRE_MINUTES": 43200,
  "MONGO_URI": "your_mongo_uri",
  "DB_NAME": "hostel_trader_db"
}
```
Run:
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
Open http://127.0.0.1:8000

## Production hosting
- Run app:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
# or
gunicorn -k uvicorn.workers.UvicornWorker -w 2 main:app -b 0.0.0.0:8000
```
- Put Nginx/Caddy in front for TLS and caching
- Set `config.json` (or adapt to env vars)
- Use MongoDB Atlas or managed Mongo with IP allowlist

## Quick API tests
Register:
```bash
curl -i -H "Content-Type: application/json" -d '{"username":"u","password":"p"}' http://127.0.0.1:8000/api/users/
```
Login:
```bash
curl -s -X POST -H "Content-Type: application/x-www-form-urlencoded" -d "username=u&password=p" http://127.0.0.1:8000/api/token/
```
List products:
```bash
curl -s http://127.0.0.1:8000/api/products/
```
Create product:
```bash
curl -i -X POST -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"name":"Pen","description":"Blue","price":1.5}' http://127.0.0.1:8000/api/products/
```
Buy now:
```bash
curl -i -X POST -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"product_id":"PRODUCT_ID","delivery_address":"Room 42"}' http://127.0.0.1:8000/api/purchases/
```
Barter:
```bash
curl -i -X POST -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"product_id_offered":"MY_ID","product_id_requested":"THEIR_ID"}' http://127.0.0.1:8000/api/barter/
```
Incoming:
```bash
curl -s -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/barter/incoming/
```
Accept/Reject:
```bash
curl -i -X POST -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/barter/REQUEST_ID/accept
curl -i -X POST -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/barter/REQUEST_ID/reject
```
Buyer address after acceptance:
```bash
curl -i -X POST -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"delivery_address":"Room 42"}' http://127.0.0.1:8000/api/barter/REQUEST_ID/address
```
Sales (seller):
```bash
curl -s -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/sales/
```
Accepted barters with address (seller):
```bash
curl -s -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/barter/accepted-with-address/
```
Notifications:
```bash
curl -s -H "Authorization: Bearer TOKEN" http://127.0.0.1:8000/api/notifications/
```

## Notes
- Built rapidly to learn prompt engineering, with gemini-cli for speed.
- PRs welcome for UX polish, tests, and CI.
