# Análise de projeto

Heurísticas para a Fase 1. Aplique na ordem abaixo e registre evidências (arquivo + trecho).

## 1. Linguagem

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `*.py`, `from flask import` | Python |
| `package.json`, `*.js`/`*.ts`, `require(` / `import` | JavaScript/Node.js |
| `go.mod`, `*.go` | Go |
| `pom.xml`, `build.gradle`, `*.java` | Java |
| `Gemfile`, `*.rb` | Ruby |
| `composer.json`, `*.php` | PHP |

Se houver mais de uma linguagem, a linguagem da API é a do entry point (`app.py`, `src/app.js`, `main`).

## 2. Framework

| Sinal | Framework |
|---|---|
| `flask` em requirements / `Flask(__name__)` | Flask |
| `django` / `manage.py` | Django |
| `fastapi` / `FastAPI()` | FastAPI |
| `express` em package.json / `require('express')` | Express |
| `@nestjs/core` | NestJS |
| `koa` | Koa |

Leia a versão em `requirements.txt` ou `package.json` quando existir.

## 3. Banco de dados

| Sinal | Banco |
|---|---|
| `sqlite3`, `sqlite:///`, arquivo `.db` | SQLite |
| `psycopg`, `pg`, `postgres` | PostgreSQL |
| `mysql`, `pymysql` | MySQL |
| `flask_sqlalchemy`, `SQLAlchemy()` | ORM SQLAlchemy (dialeto na URI) |
| `mongoose`, `mongodb` | MongoDB |
| `:memory:` | SQLite em memória |

Liste tabelas a partir de `CREATE TABLE`, models ORM ou migrations.

## 4. Domínio

Infira pelo README, nomes de rotas, tabelas e payloads:

- produtos / pedidos / checkout / carrinho → e-commerce
- courses / enrollments / checkout de curso → LMS com checkout
- tasks / users / categories → task manager
- Caso contrário, descreva com os substantivos mais frequentes nas rotas.

## 5. Arquitetura atual

Classifique com base na organização real dos arquivos:

| Observação | Classificação |
|---|---|
| Rotas, SQL, regra de negócio e config no mesmo arquivo ou em 2–4 arquivos planos | Monolítica sem camadas |
| Uma classe registra rotas, abre banco e implementa casos de uso | God Class |
| Pastas `models/` e `routes/` existem, mas rotas concentram regra, query e validação | Parcialmente organizada (fat routes) |
| `controllers/` só delegam, `models/` só persistem, rotas só mapeiam HTTP | MVC adequado |
| Estado global mutável (`db_connection`, `globalCache`) compartilhado | Acoplamento por estado global |

Conte arquivos-fonte de aplicação (exclua testes, lockfiles, README, skills).

## 6. Entry point e contrato HTTP

- Python: `if __name__ == "__main__"`, `app.run`, factory `create_app`.
- Node: `app.listen`, campo `main` do `package.json`.
- Extraia a lista de endpoints (`@app.route`, `add_url_rule`, `app.get/post`, Blueprints, `api.http`).
- Essa lista é o contrato a preservar na Fase 3, exceto endpoints administrativos inseguros explicitamente removidos.

## 7. Saída

Preencha o bloco da Fase 1 com valores concretos. Não invente versão de framework se o manifesto não informar.
