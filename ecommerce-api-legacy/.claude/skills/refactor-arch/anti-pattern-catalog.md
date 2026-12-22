# Catálogo de anti-patterns

Use estes sinais na Fase 2. Severidades seguem a escala do desafio (MVC/SOLID + segurança).

Distribuição mínima: CRITICAL, HIGH, MEDIUM e LOW. Inclui APIs deprecated.

---

## AP-01 — Credenciais hardcoded

- **Severidade:** CRITICAL
- **Sinais:** `SECRET_KEY = "..."`, `password = "..."`, `paymentGatewayKey`, `smtp`, `api_key` literais no código; health check devolvendo segredo.
- **Impacto:** vazamento de sessão, banco ou gateway; impossível rotacionar sem deploy.
- **Correção:** módulo de config lendo variáveis de ambiente; `.env.example` sem valores reais.

## AP-02 — SQL Injection / query dinâmica insegura

- **Severidade:** CRITICAL
- **Sinais:** concatenação `"SELECT ... " + str(id)`, f-string em SQL, `cursor.execute(query)` com input HTTP, endpoint que executa SQL arbitrário (`/admin/query`).
- **Impacto:** leitura/escrita total do banco.
- **Correção:** placeholders (`?`, `%s`) ou ORM; remover endpoint de SQL livre.

## AP-03 — God Class / God Module

- **Severidade:** CRITICAL
- **Sinais:** um arquivo/classe com conexão, schema, seed, rotas, pagamento, relatório e deleção; centenas de linhas misturando HTTP e persistência.
- **Impacto:** qualquer mudança quebra o sistema; testes isolados inviáveis.
- **Correção:** separar config, models, controllers, views/routes, middlewares.

## AP-04 — Endpoint administrativo destrutivo sem autenticação

- **Severidade:** CRITICAL
- **Sinais:** `POST /admin/reset-db`, `POST /admin/query`, delete em massa sem auth.
- **Impacto:** perda ou exfiltração de dados por qualquer cliente.
- **Correção:** remover se não for contrato público de produto; caso contrário, proteger com autenticação forte.

## AP-05 — Senha em texto puro ou hash fraco

- **Severidade:** CRITICAL
- **Sinais:** coluna `senha`/`pass` gravada sem hash; `hashlib.md5`; `badCrypto` caseiro; comparação de senha em SQL concatenado.
- **Impacto:** credenciais recuperáveis em vazamento.
- **Correção:** hash forte (`werkzeug.security`, `bcrypt`, `crypto.scrypt`); nunca devolver senha/hash na API.

## AP-06 — Quebra forte de MVC / regra de negócio no Controller ou na Route

- **Severidade:** HIGH
- **Sinais:** validação extensa, cálculo de totais, SQL e notificação dentro do handler HTTP; Blueprint gordo.
- **Impacto:** fluxo HTTP acoplado ao domínio; manutenção cara.
- **Correção:** controller orquestra; model persiste; route só mapeia verbo/path.

## AP-07 — Estado global mutável

- **Severidade:** HIGH
- **Sinais:** `db_connection = None` + `global`; `globalCache = {}`; conexão única `check_same_thread=False` compartilhada.
- **Impacto:** corrida, vazamento entre requests, testes não determinísticos.
- **Correção:** conexão por request (`flask.g` + teardown), sem `check_same_thread=False`. Schema criado uma vez no composition root, com conexão própria fechada em seguida.

## AP-08 — Acoplamento sem injeção / dependência concreta espalhada

- **Severidade:** HIGH
- **Sinais:** `new AppManager()` no boot com sqlite hardcoded; models importando conexão global; serviço SMTP com host/senha fixos.
- **Impacto:** troca de infra exige editar vários arquivos.
- **Correção:** composition root injeta config e dependências.

## AP-09 — Exposição de dados sensíveis na API

- **Severidade:** HIGH
- **Sinais:** `to_dict` inclui `password`; listagem de usuários devolve senha; log de cartão completo (`Processando cartão ${cc}`).
- **Impacto:** vazamento de PII e dados de pagamento.
- **Correção:** serializers sem campos secretos; mascarar PAN em logs.

## AP-10 — Query N+1

- **Severidade:** MEDIUM
- **Sinais:** `for` sobre pedidos/tasks/enrollments com `SELECT` ou `query.get` dentro do loop; relatório financeiro com callbacks aninhados por curso → matrícula → usuário → pagamento.
- **Impacto:** latência cresce com o volume.
- **Correção:** JOIN, `joinedload`/`selectinload`, ou agregação única.

## AP-11 — Validação ausente ou inconsistente

- **Severidade:** MEDIUM
- **Sinais:** `if not u or !e` apenas; `request.get_json()` sem checar tipo; update sem revalidar categoria; checkout sem formato de cartão.
- **Impacto:** dados inválidos persistidos; erros 500 em vez de 400.
- **Correção:** validar no controller antes de chamar o model.

## AP-12 — Tratamento de erro inadequado

- **Severidade:** MEDIUM
- **Sinais:** `except:` nu; `except Exception` devolvendo `str(e)` ao cliente; callback sqlite ignorando `err`; ausência de error handler central.
- **Impacto:** vazamento de detalhe interno; falhas silenciosas.
- **Correção:** middleware/handler único; mensagens genéricas ao cliente; log interno.

## AP-13 — Duplicação de código

- **Severidade:** MEDIUM
- **Sinais:** serialização de produto/pedido copiada; cálculo de `overdue` repetido em várias rotas; dois métodos de listagem de pedidos quase iguais.
- **Impacto:** correção precisa ser feita em N lugares.
- **Correção:** método no model (`to_dict`, `is_overdue`) e reuso no controller.

## AP-14 — APIs deprecated

- **Severidade:** MEDIUM
- **Sinais e equivalentes modernos:**
  - Python `datetime.utcnow()` → `datetime.now(datetime.UTC)` (deprecated desde 3.12).
  - SQLAlchemy `Model.query.get(id)` / `Query.get()` → `db.session.get(Model, id)` (legado no 2.0).
  - Flask `app.run(debug=True)` em entry de produção → debug via config/ambiente.
  - Node `new Buffer()` → `Buffer.from` / `Buffer.alloc`.
  - Express `res.send(status)` ambíguo; preferir `res.status().json()`.
  - `sqlite3` callback hell não é deprecated, mas a API Promise (`sqlite3` + wrapper ou `better-sqlite3`) é o equivalente moderno recomendado.
- **Impacto:** warnings, comportamento futuro quebrado, código difícil de atualizar.
- **Correção:** substituir pelo equivalente moderno listado.

## AP-15 — Integridade referencial ignorada

- **Severidade:** MEDIUM
- **Sinais:** `DELETE FROM users` sem apagar enrollments/payments; comentário admitindo lixo no banco.
- **Impacto:** relatórios inconsistentes, órfãos.
- **Correção:** transação com deletes em cascata ou FK `ON DELETE CASCADE`.

## AP-16 — Magic numbers e strings

- **Severidade:** LOW
- **Sinais:** `0.1`, `10000`, `priority <= 2`, lista de status inline repetida, porta `5000`/`3000` no código.
- **Impacto:** intenção obscura.
- **Correção:** constantes nomeadas no config ou no domínio.

## AP-17 — Nomenclatura ruim

- **Severidade:** LOW
- **Sinais:** `u`, `e`, `p`, `cid`, `cc`; `dados`; `self` vs closure confusa.
- **Impacto:** leitura lenta, bugs de troca de campo.
- **Correção:** nomes do domínio (`name`, `email`, `courseId`, `cardNumber`).

## AP-18 — Logging inadequado / prints de debug

- **Severidade:** LOW
- **Sinais:** `print("ERRO: " + ...)`, `print` de login com e-mail, ausência de logger.
- **Impacto:** observabilidade fraca; PII em stdout.
- **Correção:** logger com nível; sem dados sensíveis.

## AP-19 — Imports mortos e código não usado

- **Severidade:** LOW
- **Sinais:** `import json, os, sys` sem uso; `totalRevenue` exportado e nunca atualizado; helpers nunca chamados pelas rotas.
- **Impacto:** ruído e falsa sensação de funcionalidade.
- **Correção:** remover ou passar a usar de fato.

## AP-20 — DEBUG ligado e bind aberto

- **Severidade:** HIGH
- **Sinais:** `DEBUG = True`, `app.run(..., debug=True)`, `host="0.0.0.0"` junto com secret hardcoded.
- **Impacto:** debugger interativo e stack traces expostos.
- **Correção:** debug só via `FLASK_DEBUG` em desenvolvimento.
