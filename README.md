# Skill de Auditoria e Refatoração Arquitetural

Entrega do desafio Full Cycle: análise manual dos três legados, skill `refactor-arch` e refatoração MVC executada nos três projetos.

Ferramenta de referência: Claude Code (`.claude/skills/refactor-arch/`).

---

## Análise Manual

### Projeto 1 — `code-smells-project` (Python/Flask, e-commerce)

| Severidade | Problema | Justificativa |
|---|---|---|
| CRITICAL | SQL Injection em `models.py` (ex.: linha 28, concatenação `"... id = " + str(id)`; login nas linhas 109-110; busca nas linhas 289-296) | Input HTTP entra na query sem placeholder. Permite ler ou alterar o banco. |
| CRITICAL | `POST /admin/query` em `app.py:59-78` | Executa SQL arbitrário sem autenticação. |
| CRITICAL | `SECRET_KEY` hardcoded em `app.py:7` e devolvida em `/health` (`controllers.py:289`) | Segredo de sessão versionado e exposto na API. |
| CRITICAL | `POST /admin/reset-db` em `app.py:47-57` | Apaga todas as tabelas sem autenticação. |
| CRITICAL | Senhas em texto puro e campo `senha` nas listagens (`models.py:76-84`, `82`, `99`) | Credenciais vazam em qualquer GET de usuário. |
| HIGH | God module `models.py` (1-314) | Produtos, usuários, pedidos, estoque e relatório no mesmo arquivo. |
| HIGH | Conexão global mutável em `database.py:4-10` | Estado compartilhado com `check_same_thread=False`. |
| HIGH | `DEBUG = True` e `app.run(..., debug=True)` (`app.py:8`, `88`) | Debugger e traces expostos. |
| MEDIUM | N+1 em `get_pedidos_usuario` / `get_todos_pedidos` (`models.py:171-233`) | Uma query de itens e outra de produto por linha. |
| MEDIUM | `except Exception` devolvendo `str(e)` em todos os controllers | Vaza detalhe interno; não há handler central. |
| MEDIUM | Serialização de produto/pedido duplicada | Três cópias do dict de produto; duas listagens de pedido quase iguais. |
| LOW | Magic numbers no desconto (`models.py:257-262`) | Faixas 10000/5000/1000 e taxas 0.1/0.05/0.02 sem nome. |
| LOW | `print` como logging (`controllers.py:8`, `57`, `179`) | Sem nível de log; e-mail de login vai para stdout. |
| LOW | Nomes genéricos (`id`, `dados`, `cursor2`) | Dificulta leitura e sombreia builtin. |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS + checkout)

| Severidade | Problema | Justificativa |
|---|---|---|
| CRITICAL | God Class `AppManager` (`src/AppManager.js:4-138`) | Abre banco, faz seed, registra rotas e implementa checkout, relatório e delete. |
| CRITICAL | Segredos em `src/utils.js:1-6` | `paymentGatewayKey` `pk_live_...`, senha de banco e SMTP literais. |
| CRITICAL | `badCrypto` (`utils.js:17-23`) e senha default `"123456"` (`AppManager.js:68`) | Hash caseiro reversível; conta criada com senha previsível. |
| CRITICAL | Log do cartão e da chave (`AppManager.js:45`) | PAN e segredo do gateway em stdout. |
| HIGH | Callback hell no checkout e no relatório (`AppManager.js:28-77`, `80-128`) | Fluxo aninhado, erro parcial, impossível testar o caso de uso. |
| HIGH | `globalCache` mutável (`utils.js:9-14`) | Estado global entre requests. |
| HIGH | `DELETE /api/users/:id` ignora erro do SQLite (`AppManager.js:131-136`) | Responde sucesso mesmo se a query falhar. |
| MEDIUM | N+1 no relatório financeiro (`AppManager.js:83-127`) | Curso → matrículas → usuário → pagamento, com corrida no array `report`. |
| MEDIUM | Delete sem cascata | A própria resposta admite matrículas e pagamentos órfãos. |
| MEDIUM | Validação só por truthiness (`AppManager.js:35`) | Checkout aceita payload incompleto/inválido. |
| MEDIUM | API callback do `sqlite3` e respostas texto/JSON misturadas | Equivalente moderno: Promise + contrato JSON estável. |
| LOW | Variáveis `u`, `e`, `p`, `cid`, `cc` | Nomes escondem o domínio. |
| LOW | `totalRevenue` exportado e nunca usado | Código morto. |
| LOW | `cc.startsWith("4")` | Magic string da regra de pagamento. |

### Projeto 3 — `task-manager-api` (Python/Flask, parcialmente organizado)

| Severidade | Problema | Justificativa |
|---|---|---|
| CRITICAL | `SECRET_KEY = 'super-secret-key-123'` (`app.py:13`) | Segredo de aplicação versionado. |
| CRITICAL | Senhas com MD5 (`models/user.py:27-32`) | MD5 não é adequado para senha. |
| CRITICAL | `User.to_dict()` inclui `password` (`models/user.py:16-25`) | `GET /users/<id>`, `POST /users` e login vazam o hash. |
| CRITICAL | SMTP hardcoded (`services/notification_service.py:7-10`) | Usuário e senha de e-mail no código. |
| HIGH | Fat routes (`routes/task_routes.py`, `report_routes.py`, `user_routes.py`) | Validação, query, serialização e commit dentro do Blueprint. Não há controllers. |
| HIGH | Token `'fake-jwt-token-' + id` (`user_routes.py:210`) | Qualquer cliente forja identidade. |
| HIGH | `app.run(debug=True, host='0.0.0.0')` (`app.py:34`) | Debugger exposto na rede. |
| MEDIUM | N+1 em `GET /tasks` (`task_routes.py:41-56`), categorias e summary | `query.get` dentro de loop. |
| MEDIUM | `datetime.utcnow()` deprecated (`models/task.py:15-16` e vários usos) | Deprecated desde Python 3.12. |
| MEDIUM | `Query.get()` legado (`task_routes.py:67` e outros) | SQLAlchemy 2.0 recomenda `session.get`. |
| MEDIUM | `except:` nu (`task_routes.py:61-62` e deletes) | Engole erro de programação e falha de banco. |
| MEDIUM | Cálculo de `overdue` duplicado | `Task.is_overdue()` existe e as rotas reimplementam a regra. |
| LOW | Imports mortos (`app.py:7`, `task_routes.py:7`, `helpers.py`) | `os`, `sys`, `json`, `time` sem uso. |
| LOW | Magic numbers 3/200/1/5 nas rotas | Constantes já existem em `helpers.py` e não são usadas. |
| LOW | `type(tags) == list` | Preferir `isinstance`. |

---

## Construção da Skill

A skill vive em `code-smells-project/.claude/skills/refactor-arch/` e foi copiada para os outros dois projetos.

### SKILL.md

O arquivo orquestra três fases sequenciais:

1. **Análise** — detecta stack e imprime o resumo padrão. Não altera arquivos.
2. **Auditoria** — cruza o código com o catálogo, emite o relatório no template e **pausa** com `Proceed with refactoring (Phase 3)? [y/n]`.
3. **Refatoração** — só após confirmação; aplica MVC, remove endpoints admin inseguros, valida boot e endpoints.

O `SKILL.md` aponta para os Markdown de referência; o conhecimento de domínio não fica hardcoded no prompt principal.

### Arquivos de referência

| Arquivo | Área |
|---|---|
| `project-analysis.md` | Heurísticas de linguagem, framework, banco, domínio e arquitetura |
| `anti-pattern-catalog.md` | 20 anti-patterns com sinais e severidade, incluindo APIs deprecated |
| `report-template.md` | Formato do relatório da Fase 2 |
| `mvc-guidelines.md` | Camadas alvo e responsabilidades |
| `refactoring-playbook.md` | 14 transformações com antes/depois |

### Anti-patterns escolhidos

O catálogo cobre o que os três legados realmente têm: credencial hardcoded, SQL injection, God Class, endpoint admin destrutivo, senha fraca, fat controller/route, estado global, vazamento de PII, N+1, validação fraca, erro inadequado, duplicação, APIs deprecated (`datetime.utcnow`, `Query.get`, callbacks sqlite3), integridade referencial, magic numbers, nomenclatura, logging e DEBUG aberto. A distribuição inclui CRITICAL, HIGH, MEDIUM e LOW.

### Agnosticismo de tecnologia

A Fase 1 não assume Flask nem Express: detecta manifesto e entry point. O MVC alvo descreve responsabilidades, com árvores distintas para Python e Node. O playbook traz exemplos nas duas sintaxes. A Fase 3 manda adaptar: monólito ganha estrutura nova; projeto já em `models/` + `routes/` ganha controllers, config e error handler.

### Desafios

- O projeto 3 já tinha pastas de camada, mas as rotas concentravam regra. A skill trata “parcialmente organizado” como MVC incompleto, não como pronto.
- Contratos HTTP precisavam continuar iguais (paths, status, campos de produto). Segurança mudou só o que vazava (senha, `SECRET_KEY`, SQL admin).
- Na revisão, dois findings do próprio relatório ainda estavam no código: senha padrão `"123456"` no checkout e conexão global no `database.py`. O playbook ganhou T-15 (senha obrigatória no cadastro) e o T-09 passou a mostrar a conexão por request. A Fase 3 agora confere cada CRITICAL e HIGH do relatório antes de encerrar. A skill foi executada de novo depois desse ajuste.
- `/admin/query` e `/admin/reset-db` saíram porque não eram contrato de produto. `GET /api/admin/financial-report` permaneceu: está em `api.http`.

---

## Resultados

A Fase 3 foi executada nos três projetos. Relatórios da Fase 2 (código original, com arquivo e linha):

- `reports/audit-project-1.md`
- `reports/audit-project-2.md`
- `reports/audit-project-3.md`

### Contagem por severidade

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|
| code-smells-project | 5 | 4 | 4 | 3 | 16 |
| ecommerce-api-legacy | 4 | 3 | 4 | 3 | 14 |
| task-manager-api | 4 | 3 | 5 | 3 | 15 |

### Antes / depois

**code-smells-project**

Antes: `app.py`, `controllers.py`, `models.py`, `database.py` — SQL concatenado, admin aberto, senha em claro.

Depois:

```
app.py
src/app.py
src/config/settings.py
src/models/{database,produto_model,usuario_model,pedido_model}.py
src/views/routes.py
src/controllers/{produto,usuario,pedido,sistema}_controller.py
src/middlewares/error_handler.py
```

**ecommerce-api-legacy**

Antes: `src/app.js`, `src/AppManager.js`, `src/utils.js`.

Depois:

```
src/app.js
src/config/index.js
src/models/
src/views/routes.js
src/controllers/
src/services/
src/middlewares/errorHandler.js
```

**task-manager-api**

Antes: `models/`, `routes/`, `services/`, `utils/` com fat routes.

Depois:

```
app.py
seed.py
src/app.py
src/config/settings.py
src/models/
src/views/
src/controllers/
src/services/
src/middlewares/error_handler.py
```

### Decisões de segurança na refatoração

- Removidos `POST /admin/query` e `POST /admin/reset-db` (fora do contrato de produto).
- Mantidos endpoints de produto, inclusive `GET /api/admin/financial-report` e `DELETE /api/users/:id`.
- Queries parametrizadas / ORM.
- Senhas com hash (`werkzeug` / `scrypt`). Respostas sem senha/hash.
- Checkout do LMS exige `pwd` para criar usuário novo. Sem senha, responde 400 e não usa `"123456"`.
- `code-smells-project` abre uma conexão SQLite por request e fecha no teardown. Não há mais conexão global com `check_same_thread=False`.
- `/health` do e-commerce não devolve mais `SECRET_KEY`.
- Login do task manager emite token assinado com `SECRET_KEY` de ambiente, mantendo o campo `token`.

### Checklist de validação

#### Projeto 1 — code-smells-project

**Fase 1**
- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.1.1)
- [x] Domínio descrito corretamente (e-commerce)
- [x] Número de arquivos analisados condiz com a realidade (4)

**Fase 2**
- [x] Relatório segue o template
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados CRITICAL → LOW
- [x] Mínimo de 5 findings (16)
- [x] APIs deprecated: o legado Flask 3.1.1 não usava `utcnow`; o catálogo cobre o tema e o projeto 3 exercita a detecção
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3**
- [x] Estrutura MVC
- [x] Config extraída, sem secret hardcoded
- [x] Models por domínio
- [x] Views/Routes só mapeiam HTTP
- [x] Controllers concentram o fluxo
- [x] Error handling centralizado
- [x] Entry point `app.py`
- [x] Aplicação inicia sem erros
- [x] Endpoints originais de produto respondem

#### Projeto 2 — ecommerce-api-legacy

**Fase 1**
- [x] Linguagem JavaScript/Node.js
- [x] Framework Express 4.18.2
- [x] Domínio LMS com checkout
- [x] 3 arquivos-fonte originais

**Fase 2**
- [x] Template, arquivo/linha, ordem, 14 findings, 1+ CRITICAL
- [x] Finding de API deprecated/callback sqlite3
- [x] Pausa de confirmação prevista na skill

**Fase 3**
- [x] MVC, config, models, routes, controllers, error handler, entry `src/app.js`
- [x] App sobe; checkout, relatório e delete respondem

#### Projeto 3 — task-manager-api

**Fase 1**
- [x] Python + Flask 3.0.0
- [x] Domínio Task Manager
- [x] Arquivos de models/routes/services contabilizados

**Fase 2**
- [x] 15 findings, CRITICAL presente, deprecated `utcnow` e `Query.get`
- [x] Relatório no template

**Fase 3**
- [x] Controllers extraídos; rotas só delegam
- [x] App sobe após seed; todos os endpoints de produto respondem

### Logs de validação

Python 3.12 não estava no host; os venvs usaram **Python 3.13.7**. Apps subiram em portas distintas para validação simultânea (5000/3000/3001 estavam ocupadas no host).

```
# Projeto 1 — porta 5011
SERVIDOR INICIADO
Rodando em http://localhost:5011
Running on http://127.0.0.1:5011
GET /                         200
GET /health                   200
GET /produtos                 200
GET /produtos/1               200
GET /produtos/busca?q=Mouse   200
POST /produtos                201
PUT /produtos/<id>            200
DELETE /produtos/<id>         200
GET /usuarios                 200
GET /usuarios/1               200
POST /usuarios                201
POST /login                   200
POST /pedidos                 201
GET /pedidos                  200
GET /pedidos/usuario/1        200
PUT /pedidos/<id>/status      200
GET /relatorios/vendas        200
POST /admin/query             404 (removido)
POST /admin/reset-db          404 (removido)

# Projeto 2 — porta 3011
LMS API rodando na porta 3011...
POST /api/checkout (card 4...)           200 {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout (card 5...)           400 Pagamento recusado
GET  /api/admin/financial-report         200
DELETE /api/users/1                      200

# Projeto 3 — porta 5012
Seed concluído com sucesso! 3 usuários, 4 categorias, 10 tasks
Running on http://127.0.0.1:5012
GET /                      200
GET /health                200
GET /tasks                 200
GET /tasks/<id>            200
GET /tasks/search          200
GET /tasks/stats           200
POST /tasks                201
PUT /tasks/<id>            200
DELETE /tasks/<id>         200
GET /users                 200
GET /users/<id>            200
POST /users                201
PUT /users/<id>            200
DELETE /users/<id>         200
GET /users/<id>/tasks      200
POST /login                200
GET /reports/summary       200
GET /reports/user/<id>     200
GET /categories            200
POST /categories           201
PUT /categories/<id>       200
DELETE /categories/<id>    200
```

### Comportamento da skill em stacks diferentes

- Flask monolítico: reescrita completa para `src/` MVC.
- Express: God Class virou models + controllers + routes; callbacks viraram Promises.
- Flask já em Blueprints: manteve o contrato das rotas e introduziu controllers, config e error handler.

---

## Como Executar

### Pré-requisitos

- Claude Code (ou Gemini CLI / Codex, adaptando o path da skill)
- Python 3.12+ (neste host: `python3.13`)
- Node.js 18+

### Invocar a skill

```bash
cd code-smells-project
claude "/refactor-arch"

cd ../ecommerce-api-legacy
claude "/refactor-arch"

cd ../task-manager-api
claude "/refactor-arch"
```

A Fase 2 imprime o relatório e espera `y` antes de alterar arquivos. Os três projetos deste repositório **já estão refatorados**; rode a skill apenas se quiser repetir o fluxo sobre um legado.

### Subir as APIs refatoradas

**Projeto 1**

```bash
cd code-smells-project
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
# http://localhost:5000
```

**Projeto 2**

```bash
cd ecommerce-api-legacy
npm install
cp .env.example .env
npm start
# http://localhost:3000
# exemplos em api.http
```

**Projeto 3**

```bash
cd task-manager-api
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py
python app.py
# http://localhost:5000
```

### Validar

```bash
curl -s http://localhost:5000/health
curl -s http://localhost:5000/produtos
curl -s http://localhost:3000/api/admin/financial-report
curl -s http://localhost:5000/tasks
```

Login de exemplo do e-commerce: `admin@loja.com` / `admin123`.  
Login de exemplo do task manager: `joao@email.com` / `1234`.
