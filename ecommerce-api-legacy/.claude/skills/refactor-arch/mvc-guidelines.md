# Guidelines de arquitetura MVC

Estrutura alvo da Fase 3. Adapte nomes à linguagem, não as responsabilidades.

## Árvore de referência

Python/Flask:

```
src/
├── config/settings.py
├── models/
├── views/routes.py
├── controllers/
├── middlewares/error_handler.py
└── app.py
app.py                 # entry point fino (opcional, delega a src.app)
```

Node/Express:

```
src/
├── config/index.js
├── models/
├── views/routes.js
├── controllers/
├── middlewares/errorHandler.js
└── app.js             # composition root + listen
```

Projetos já parcialmente organizados (`models/`, `routes/`, `services/`) devem **completar** MVC: extrair controllers, config e error handler; routes deixam de conter regra de negócio.

## Responsabilidades

### Config

- Único lugar com porta, URI de banco, debug, secrets.
- Lê `os.environ` / `process.env`.
- Sem senha, API key ou `SECRET_KEY` literal de produção.
- Constantes de domínio (status válidos, limites) podem viver aqui ou no model.

### Models

- Schema, persistência, queries, invariantes de dados.
- Sem `request`, `response`, `jsonify`, `res.json`.
- Queries parametrizadas ou ORM.
- Serialização segura (`to_dict` sem senha).
- Um model por agregado (produto, pedido, usuário, task, curso).

### Views / Routes

- Mapeiam método + path para um controller.
- Não calculam regra, não abrem cursor, não hasheiam senha.
- Podem aplicar parsers HTTP mínimos; a validação de negócio fica no controller.

### Controllers

- Orquestram o caso de uso: validar input, chamar models/services, devolver payload + status.
- Sem SQL.
- Sem detalhes de driver.

### Services (quando existirem)

- Integrações (pagamento, e-mail, cache).
- Credenciais via config.

### Middlewares / Error handler

- Captura exceções não tratadas.
- Resposta JSON estável (`erro`/`error`) sem stack trace.
- 404 e 405 quando o framework permitir.

### Entry point / composition root

- Cria o app, carrega config, registra rotas, registra error handler, inicializa banco.
- Não contém regra de negócio.

## Regras transversais

1. Preservar paths e verbos dos endpoints de produto.
2. Remover `/admin/query` e reset de banco sem autenticação; documentar.
3. Endpoints de produto documentados (incluindo relatórios usados pelo cliente) permanecem.
4. Health check não devolve segredos.
5. Transações em operações com múltiplas escritas (pedido, checkout, delete com cascata).
6. CORS e JSON body conforme o projeto original.
7. Entry point original (`python app.py`, `npm start`) continua funcionando.
