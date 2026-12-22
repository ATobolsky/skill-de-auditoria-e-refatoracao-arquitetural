# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, reestruturada no padrão MVC.

## Como rodar

```bash
npm install
cp .env.example .env
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Estrutura MVC

```
src/app.js                      # composition root
src/config/index.js
src/models/
src/views/routes.js
src/controllers/
src/services/
src/middlewares/errorHandler.js
```

## Decisões

- `GET /api/admin/financial-report` permanece: faz parte do contrato documentado em `api.http`.
- `DELETE /api/users/:id` permanece e agora remove matrículas e pagamentos em transação. A mensagem original foi mantida para preservar o contrato de resposta.
- Senhas passam a usar `scrypt`. Cartão e chave de gateway não são mais logados.
