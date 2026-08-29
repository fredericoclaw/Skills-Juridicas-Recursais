---
tipo: atlas
titulo: Log
atualizado: 2026-08-29
---

# Log

Registro cronológico, **append-only**. Entrada nova vai no fim.

Formato fixo — `## [AAAA-MM-DD] <operacao> | <descricao>` — para permitir leitura por linha de
comando: `grep "^## \[" log.md | tail -5`.

Operações: `ingest` · `query` · `lint` · `schema`

---

## [2026-08-29] schema | Wiki inicializada — estrutura, CLAUDE.md, templates, índice e lint
