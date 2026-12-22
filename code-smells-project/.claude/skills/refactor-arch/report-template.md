# Template de relatório de auditoria

A Fase 2 deve emitir exatamente esta estrutura (Markdown). Preencha valores reais.

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome-do-projeto>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <título do anti-pattern>
File: <arquivo>:<linha> ou <arquivo>:<início>-<fim>
Description: <o que foi encontrado, com evidência>
Impact: <consequência>
Recommendation: <correção alinhada ao playbook>

### [HIGH] <título>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

### [MEDIUM] <título>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

### [LOW] <título>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

================================
Total: <N> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Regras

1. Ordenar findings por severidade: CRITICAL, HIGH, MEDIUM, LOW.
2. Cada finding tem `File:` com caminho relativo ao projeto e linha(s) conferidas no código.
3. Mínimo de 5 findings; pelo menos 1 CRITICAL ou HIGH.
4. Incluir finding de API deprecated quando o código usar alguma.
5. Não alterar arquivos até a confirmação humana após a linha de pausa.
6. Títulos devem corresponder a itens do catálogo quando aplicável.
