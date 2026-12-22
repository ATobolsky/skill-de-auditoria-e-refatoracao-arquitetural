================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~580 lines of code

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] SQL Injection
File: models.py:28
Description: `get_produto_por_id` monta SQL com concatenação: `"SELECT * FROM produtos WHERE id = " + str(id)`. O mesmo padrão aparece em criar/atualizar/deletar produto (linhas 47-68), usuário (91, 109-110, 127-128), pedido (140-165, 174, 188, 192, 280) e busca (289-296).
Impact: qualquer parâmetro controlado pelo cliente pode alterar a query e ler ou destruir o banco.
Recommendation: usar placeholders `?` em todas as queries (playbook T-02).

### [CRITICAL] Endpoint de SQL arbitrário
File: app.py:59-78
Description: `POST /admin/query` lê `sql` do body e executa `cursor.execute(query)` sem autenticação, autorização ou allowlist.
Impact: execução remota de qualquer SQL, inclusive DROP/SELECT de senhas.
Recommendation: remover o endpoint; não faz parte do contrato público de produto (T-05).

### [CRITICAL] Credenciais hardcoded e vazamento no health check
File: app.py:7
Description: `SECRET_KEY` está fixa como `minha-chave-super-secreta-123`. O health check em `controllers.py:289` devolve a mesma chave no JSON, além de `debug: True`.
Impact: sessões Flask podem ser forjadas; o segredo vaza para qualquer cliente de `/health`.
Recommendation: ler `SECRET_KEY` do ambiente e remover segredos da resposta de health (T-01, T-14).

### [CRITICAL] Reset de banco sem autenticação
File: app.py:47-57
Description: `POST /admin/reset-db` apaga `itens_pedido`, `pedidos`, `produtos` e `usuarios` sem qualquer autenticação.
Impact: qualquer cliente zera a base de produção.
Recommendation: remover o endpoint administrativo inseguro (T-05).

### [CRITICAL] Senhas em texto puro e devolvidas pela API
File: models.py:76-84
Description: usuários seed e `criar_usuario` gravam senha em claro (`admin123`, `123456`). `get_todos_usuarios` e `get_usuario_por_id` incluem o campo `senha` na resposta (linhas 82 e 99). O login compara senha concatenada no SQL (`models.py:109-110`).
Impact: vazamento imediato de credenciais e impossibilidade de armazenamento seguro.
Recommendation: hash forte, login por verificação de hash e serializer sem senha (T-06).

### [HIGH] God Module
File: models.py:1-314
Description: um único módulo concentra produtos, usuários, login, pedidos, estoque, busca e relatório de vendas, com SQL, regra de desconto e serialização.
Impact: qualquer mudança de domínio arrisca regressão nos demais; testes isolados são inviáveis.
Recommendation: separar models por agregado e controllers por caso de uso (T-03, T-04).

### [HIGH] Estado global mutável de conexão
File: database.py:4-10
Description: `db_connection` global é criado uma vez com `check_same_thread=False` e reutilizado por toda a aplicação.
Impact: corrida entre requests, dificuldade de teste e acoplamento total ao SQLite local.
Recommendation: encapsular a conexão a partir do config, inicializada no composition root (T-09).

### [HIGH] DEBUG ligado e bind em todas as interfaces
File: app.py:8
Description: `app.config["DEBUG"] = True` e `app.run(host="0.0.0.0", port=5000, debug=True)` (linha 88).
Impact: debugger interativo e stack traces expostos em rede.
Recommendation: debug somente via variável de ambiente (AP-20, T-01).

### [HIGH] Regra de negócio e efeitos colaterais no controller
File: controllers.py:188-216
Description: `criar_pedido` valida payload, chama o model, e ainda dispara “e-mail/SMS/push” via `print`. `health_check` (266-292) abre cursor e consulta três tabelas.
Impact: controllers deixam de ser orquestradores HTTP e passam a concentrar infraestrutura.
Recommendation: controller só orquestra; persistência no model; health no controller fino sem SQL inline (T-04).

### [MEDIUM] Queries N+1 na listagem de pedidos
File: models.py:171-201
Description: para cada pedido, `get_pedidos_usuario` busca itens e, para cada item, o nome do produto. `get_todos_pedidos` (203-233) repete o mesmo padrão.
Impact: número de queries cresce com pedidos × itens.
Recommendation: JOIN único e agrupamento em memória (T-07).

### [MEDIUM] Tratamento de erro inconsistente e vazamento de exceção
File: controllers.py:5-12
Description: cada função captura `Exception` e devolve `str(e)` ao cliente. Não há error handler central.
Impact: detalhes internos vazam; respostas 500 variam por endpoint.
Recommendation: middleware de erro único e mensagens genéricas (T-08).

### [MEDIUM] Duplicação de serialização e listagem
File: models.py:12-21
Description: o dicionário de produto é copiado em `get_todos_produtos`, `get_produto_por_id` e `buscar_produtos`. A montagem de pedido+itens é duplicada em `get_pedidos_usuario` e `get_todos_pedidos`.
Impact: correção de contrato precisa ser feita em vários pontos.
Recommendation: helpers `produto_to_dict` / `carregar_pedidos` no model (AP-13).

### [MEDIUM] Validação incompleta em atualização e login
File: controllers.py:64-90
Description: `atualizar_produto` não revalida tamanho do nome nem categoria, ao contrário de `criar_produto`. `login` assume `request.get_json()` não nulo (linha 170) e quebra se o body for vazio.
Impact: dados inválidos persistidos ou 500 em vez de 400.
Recommendation: validar no controller antes do model (T-12).

### [LOW] Magic numbers no relatório de vendas
File: models.py:257-262
Description: faixas `10000`, `5000`, `1000` e taxas `0.1`, `0.05`, `0.02` estão soltas no cálculo de desconto.
Impact: regra comercial opaca.
Recommendation: constantes nomeadas (T-13).

### [LOW] Logging por print
File: controllers.py:8
Description: listagens, criação, login e reset usam `print` (`controllers.py:8`, `57`, `179`; `app.py:56`).
Impact: sem níveis de log; e-mails de login vão para stdout.
Recommendation: logger da aplicação, sem PII desnecessária (AP-18).

### [LOW] Nomenclatura genérica
File: controllers.py:14
Description: parâmetros `id` sombreiam o builtin; variáveis `dados`, `db`, `cursor2`, `cursor3` não expressam o domínio.
Impact: leitura mais lenta e risco de sombreamento.
Recommendation: nomes como `produto_id`, `pedido_cursor` (AP-17).

================================
Total: 16 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
