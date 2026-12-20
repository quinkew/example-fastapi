# Постараюсь сделать проект со всем своим стеком
Python, FastAPI, Asyncio, PSQL, Redis, RabbitMQ, Docker, HTML, CSS, Linux, Grafana, Prometheus, Loki
Полная документация будет доступна после установки репозитория.

## Как установить и запустить:
### 1. Через Docker
```
docker compose up -d
```
### 2. Вручную 

```
git clone https://github.com/quinkew/example-fastapi
```
```
cd example-fastapi
```
```
python -m venv venv
```
### Активация для Windows
```
venv\Scripts\activate
```
### Активация для macOS и Linux
```
source venv/bin/activate
```
### Установка зависимостей
```
pip install -r requirements.txt
```
```
uvicorn server.main:app
```

В браузере после поднятия сервера http://locaclhost:8000/docs