================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express 4.18.2
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] God Class
File: src/AppManager.js:4-138
Description: `AppManager` abre o SQLite, cria schema, faz seed, registra todas as rotas e implementa checkout, relatório financeiro e deleção de usuário.
Impact: HTTP, persistência e regra de pagamento no mesmo tipo; MVC inexistente.
Recommendation: separar database, models, controllers, routes e composition root (T-03).

### [CRITICAL] Credenciais e chave de gateway hardcoded
File: src/utils.js:1-6
Description: `dbUser`, `dbPass`, `paymentGatewayKey: "pk_live_1234567890abcdef"` e `smtpUser` estão literais no código.
Impact: chave de pagamento de produção aparente e senha de banco versionadas.
Recommendation: ler segredos de `process.env` (T-01).

### [CRITICAL] Hash de senha caseiro e senha default
File: src/utils.js:17-23
Description: `badCrypto` apenas concatena Base64 truncado. No checkout, usuário novo sem `pwd` recebe `"123456"` (`AppManager.js:68`).
Impact: senhas reversíveis/colidíveis; contas criadas com senha previsível.
Recommendation: `crypto.scrypt` com salt; exigir senha no cadastro implícito (T-06).

### [CRITICAL] Log de número de cartão e chave de pagamento
File: src/AppManager.js:45
Description: `console.log` imprime o PAN completo e `config.paymentGatewayKey`.
Impact: dados de cartão e segredo do gateway em stdout.
Recommendation: não logar PAN nem chave; no máximo últimos 4 dígitos (AP-09).

### [HIGH] Callback hell e ausência de camadas
File: src/AppManager.js:28-77
Description: o checkout aninha `db.get`/`db.run` com closures `processPaymentAndEnroll`; o relatório (80-128) aninha quatro níveis de callbacks.
Impact: fluxo ilegível, tratamento de erro parcial, impossível testar o caso de uso isolado.
Recommendation: models com Promise e controller linear (T-04).

### [HIGH] Estado global mutável
File: src/utils.js:9-14
Description: `globalCache` e `totalRevenue` são mutáveis no módulo; `logAndCache` escreve no cache global a cada checkout.
Impact: vazamento entre requests e testes acoplados.
Recommendation: encapsular cache em serviço injetável ou remover se não for contrato (T-09).

### [HIGH] DELETE de usuário sem checagem de erro nem autorização
File: src/AppManager.js:131-136
Description: `DELETE /api/users/:id` ignora `err` do SQLite e responde sucesso mesmo se a query falhar. Não há autenticação.
Impact: falha silenciosa e deleção por qualquer cliente.
Recommendation: tratar erro no model/controller; manter o endpoint de produto, mas com tratamento correto (T-08). O contrato em `api.http` permanece.

### [MEDIUM] N+1 no relatório financeiro
File: src/AppManager.js:83-127
Description: para cada curso busca matrículas; para cada matrícula busca usuário e pagamento.
Impact: explosão de queries e condição de corrida no array `report` (ordem não determinística).
Recommendation: JOIN/agregação única (T-07).

### [MEDIUM] Integridade referencial ignorada
File: src/AppManager.js:131-135
Description: a deleção remove só `users` e a própria resposta admite que matrículas e pagamentos “ficaram sujos”.
Impact: relatório financeiro passa a contar alunos inexistentes.
Recommendation: transação com cascata (T-11).

### [MEDIUM] Validação mínima no checkout
File: src/AppManager.js:35
Description: só testa truthiness de `usr`, `eml`, `c_id` e `card`. Não valida formato de e-mail nem tipo de `c_id`. Usuário existente é matriculado sem conferir senha.
Impact: payloads inválidos entram no fluxo de pagamento.
Recommendation: validar no controller (T-12).

### [MEDIUM] API de callback sqlite3 e respostas inconsistentes
File: src/AppManager.js:37-48
Description: todo o acesso usa a API callback legada do `sqlite3`; erros misturam `res.send("Erro DB")` texto puro com JSON de sucesso.
Impact: contrato HTTP irregular e código difícil de evoluir para async/await (equivalente moderno: wrapper Promise).
Recommendation: promisificar o driver e padronizar JSON (AP-14, T-08).

### [LOW] Nomenclatura críptica
File: src/AppManager.js:29-33
Description: `u`, `e`, `p`, `cid`, `cc` escondem usuário, e-mail, senha, curso e cartão.
Impact: troca acidental de campos.
Recommendation: `name`, `email`, `password`, `courseId`, `cardNumber` (AP-17).

### [LOW] Export morto
File: src/utils.js:10
Description: `totalRevenue` é exportado e nunca atualizado; `dbUser`/`dbPass` não são usados na conexão `:memory:`.
Impact: ruído e falsa configuração.
Recommendation: remover símbolos mortos (AP-19).

### [LOW] Magic string de aprovação de cartão
File: src/AppManager.js:46
Description: pagamento aprovado se `cc.startsWith("4")`.
Impact: regra de gateway implícita.
Recommendation: constante `APPROVED_CARD_PREFIX = "4"` no service de pagamento (T-13).

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
