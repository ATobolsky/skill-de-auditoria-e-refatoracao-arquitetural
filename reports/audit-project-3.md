================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   12 analyzed | ~780 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] SECRET_KEY hardcoded
File: app.py:13
Description: `app.config['SECRET_KEY'] = 'super-secret-key-123'`.
Impact: sessões/tokens assinados podem ser forjados.
Recommendation: ler de ambiente no módulo de config (T-01).

### [CRITICAL] Hash MD5 de senha
File: models/user.py:27-32
Description: `set_password` e `check_password` usam `hashlib.md5`, inadequado para senhas.
Impact: hashes quebráveis por rainbow table.
Recommendation: `werkzeug.security.generate_password_hash` (T-06).

### [CRITICAL] Senha/hash expostos na API
File: models/user.py:16-25
Description: `User.to_dict()` inclui `password`. `GET /users/<id>` (`routes/user_routes.py:33`) e o login (`user_routes.py:209`) devolvem esse dicionário. `POST /users` também retorna `to_dict()` com hash (linha 85).
Impact: vazamento de material de autenticação.
Recommendation: serializer público sem `password` (T-06).

### [CRITICAL] Credenciais SMTP hardcoded
File: services/notification_service.py:7-10
Description: `email_user = 'taskmanager@gmail.com'` e `email_password = 'senha123'` no construtor.
Impact: credencial de e-mail versionada; serviço inutilizável com segurança.
Recommendation: config por ambiente; não commitar senha (T-01).

### [HIGH] Fat routes — regra de negócio nas views
File: routes/task_routes.py:11-62
Description: `get_tasks` serializa, calcula overdue e busca user/category. `create_task` (85-154) valida, persiste e commita. `report_routes.py:12-101` monta o relatório inteiro na rota. Não há controllers.
Impact: MVC incompleto apesar das pastas `models/` e `routes/`; rotas impossíveis de testar sem HTTP.
Recommendation: extrair controllers e deixar blueprints só como mapeamento (T-04).

### [HIGH] Token de autenticação falso
File: routes/user_routes.py:207-210
Description: login devolve `'token': 'fake-jwt-token-' + str(user.id)` sem assinatura nem expiração.
Impact: qualquer cliente forja identidade incrementando o id.
Recommendation: emitir token assinado com `SECRET_KEY` de ambiente, preservando o campo `token` no JSON.

### [HIGH] DEBUG em produção no entry point
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: debugger Werkzeug exposto na rede.
Recommendation: debug via `FLASK_DEBUG` (AP-20).

### [MEDIUM] Queries N+1
File: routes/task_routes.py:41-56
Description: para cada task, `User.query.get` e `Category.query.get`. `GET /users` usa `len(u.tasks)` (user_routes.py:22) disparando lazy load. `GET /categories` conta tasks por categoria em loop (`report_routes.py:163`). Relatório de summary busca tasks por usuário em loop (`report_routes.py:54-56`).
Impact: latência proporcional ao volume.
Recommendation: `joinedload` e agregações (T-07).

### [MEDIUM] API deprecated: datetime.utcnow
File: models/task.py:15-16
Description: `default=datetime.utcnow` e `onupdate=datetime.utcnow`. O mesmo deprecated aparece em `task_routes.py:31`, `report_routes.py:35`, `seed.py:66`, `helpers.py:38`. Removido/deprecated desde Python 3.12.
Impact: warnings e comportamento futuro incerto.
Recommendation: `datetime.now(datetime.UTC)` (T-10).

### [MEDIUM] API deprecated: Query.get
File: routes/task_routes.py:67
Description: `Task.query.get(task_id)` e dezenas de `User.query.get` / `Category.query.get` (`task_routes.py:42,51,117,122`; `user_routes.py:29`; `report_routes.py:105`). SQLAlchemy 2.0 trata `Query.get()` como legado.
Impact: API em vias de remoção.
Recommendation: `db.session.get(Model, id)` (T-10).

### [MEDIUM] except nu e erros engolidos
File: routes/task_routes.py:61-62
Description: `except:` em listagem, delete de task, create/update/delete de categoria e update/delete de usuário. Sem error handler central.
Impact: falhas mascaradas como 500 genérico; bugs de programação também são engolidos.
Recommendation: capturar exceções específicas e registrar handler global (T-08).

### [MEDIUM] Duplicação da regra de overdue
File: routes/task_routes.py:30-39
Description: o bloco que decide `overdue` se repete em get_tasks, get_task, get_user_tasks, stats e reports, apesar de `Task.is_overdue()` já existir (`models/task.py:50-60`).
Impact: divergência futura da regra.
Recommendation: usar o método do model (AP-13).

### [LOW] Imports não utilizados
File: app.py:7
Description: `import os, sys, json, datetime` — só `datetime` é usado. `task_routes.py:7` importa `json, os, sys, time` sem uso. `helpers.py` importa `os, json, sys, math, hashlib` sem uso. `report_routes.py:8` importa `json` sem uso.
Impact: ruído.
Recommendation: remover imports mortos (AP-19).

### [LOW] Magic numbers de prioridade e título
File: routes/task_routes.py:96-114
Description: limites `3`, `200`, `1` e `5` repetidos; `report_routes.py:129` usa `priority <= 2` para “high priority”. `utils/helpers.py` já define `MIN_TITLE_LENGTH` etc., mas as rotas não usam.
Impact: regra duplicada e opaca.
Recommendation: constantes de `helpers` / config (T-13).

### [LOW] Comparação de tipo com `type() ==`
File: routes/task_routes.py:141
Description: `if type(tags) == list` em vez de `isinstance`.
Impact: estilo frágil e menos legível.
Recommendation: `isinstance(tags, list)` (AP-16/qualidade).

================================
Total: 15 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
