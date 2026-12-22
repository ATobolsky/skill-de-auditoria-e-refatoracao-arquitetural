# task-manager-api

API de Task Manager em Python/Flask, reestruturada no padrão MVC.

## Como rodar

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. Rode `seed.py` antes do primeiro uso com dados de exemplo.

## Estrutura MVC

```
app.py
src/app.py
src/config/settings.py
src/models/
src/views/
src/controllers/
src/services/
src/middlewares/error_handler.py
```
