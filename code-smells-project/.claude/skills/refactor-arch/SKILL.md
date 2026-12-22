---
name: refactor-arch
description: Analisa, audita e refatora projetos backend para o padrão MVC. Detecta stack, gera relatório de anti-patterns com severidade e arquivo/linha, pausa para confirmação e só então reestrutura o código, validando boot e endpoints.
---

# refactor-arch

Skill agnóstica de tecnologia para auditoria e refatoração arquitetural rumo a MVC.

Leia **todos** os arquivos de referência desta pasta antes de agir:

| Arquivo | Uso |
|---|---|
| `project-analysis.md` | Fase 1 — detecção de stack e mapeamento |
| `anti-pattern-catalog.md` | Fase 2 — catálogo com sinais e severidades |
| `report-template.md` | Fase 2 — formato obrigatório do relatório |
| `mvc-guidelines.md` | Fase 3 — responsabilidades das camadas |
| `refactoring-playbook.md` | Fase 3 — transformações antes/depois |

Execute as três fases **em sequência**. Não pule a pausa da Fase 2.

---

## Fase 1 — Análise

1. Liste os arquivos de código (ignore `node_modules`, `.venv`, `venv`, `.git`, `__pycache__`).
2. Detecte linguagem, framework, banco, domínio e arquitetura atual usando `project-analysis.md`.
3. Conte arquivos-fonte e tabelas/entidades quando existirem.
4. Imprima o resumo exatamente neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:      <framework + versão se conhecida>
Dependencies:  <principais>
Domain:        <domínio>
Architecture:  <descrição da organização atual>
Source files:  <N> files analyzed
DB tables:     <lista ou N/A>
================================
```

Não modifique nenhum arquivo nesta fase.

---

## Fase 2 — Auditoria

1. Cruze o código com **cada** anti-pattern de `anti-pattern-catalog.md`.
2. Inclua APIs deprecated quando o catálogo indicar.
3. Cada finding precisa de arquivo e linha (ou intervalo) reais, lidos no código.
4. Ordene CRITICAL → HIGH → MEDIUM → LOW.
5. Gere o relatório no formato de `report-template.md`.
6. Imprima o relatório completo.
7. **PAUSE e peça confirmação** antes de qualquer alteração:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Se a resposta não for afirmativa (`y`, `yes`, `s`, `sim`), encerre sem modificar arquivos.

Mínimos: pelo menos 5 findings e pelo menos 1 CRITICAL ou HIGH.

---

## Fase 3 — Refatoração MVC + validação

Só execute após confirmação explícita.

1. Siga `mvc-guidelines.md` para a estrutura alvo.
2. Aplique as transformações de `refactoring-playbook.md` aos findings da Fase 2.
3. Preserve o comportamento dos endpoints de produto (método, path, contrato de request/response).
4. Extraia configuração para módulo de config; leia segredos de ambiente. Sem credenciais hardcoded.
5. Use queries parametrizadas / ORM. Sem concatenação de SQL.
6. Centralize tratamento de erros.
7. Endpoints administrativos inseguros (`/admin/query`, reset de banco sem autenticação) **não** fazem parte do contrato de produto: remova-os e documente a decisão. Mantenha endpoints de produto documentados.
8. Não exponha senhas, hashes, `SECRET_KEY` ou números de cartão em respostas ou logs.
9. Adapte a estrutura ao projeto: um monólito exige reorganização completa; um projeto já parcialmente em camadas exige completar MVC (controllers, config, error handler) sem quebrar rotas.
10. Antes de concluir, releia o relatório da Fase 2 e confira **cada** finding CRITICAL e HIGH no código refatorado:
    - abra o arquivo citado e confirme que o sinal do finding sumiu;
    - se o finding era senha padrão no cadastro, confirme que a senha passou a ser obrigatória e que não existe fallback (`password || "123456"` ou equivalente);
    - se o finding era conexão global com `check_same_thread=False`, confirme que cada request abre e fecha a própria conexão;
    - se qualquer CRITICAL ou HIGH ainda estiver no código, corrija e confira de novo. Não imprima PHASE 3 COMPLETE enquanto restar um deles.
11. Valide:
    - a aplicação sobe sem erro;
    - os endpoints originais de produto respondem;
    - nenhum CRITICAL ou HIGH do relatório permanece.
12. Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

Se a validação falhar, corrija e valide de novo antes de encerrar.
