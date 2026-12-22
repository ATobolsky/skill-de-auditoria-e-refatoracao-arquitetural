# code-smells-project

API de E-commerce em Python/Flask, reestruturada no padrão MVC.

## Como rodar

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot.

## Estrutura MVC

```
app.py                      # entry point
src/app.py                  # composition root
src/config/settings.py      # configuração via ambiente
src/models/                 # persistência
src/views/routes.py         # mapeamento HTTP
src/controllers/            # casos de uso
src/middlewares/error_handler.py
```

## Decisões de segurança

- `POST /admin/query` e `POST /admin/reset-db` foram removidos: não faziam parte do contrato de produto e permitiam SQL arbitrário e wipe do banco sem autenticação.
- Senhas passam a ser armazenadas com hash. Listagens de usuários não devolvem o campo `senha`.
- `/health` não expõe `SECRET_KEY`.
