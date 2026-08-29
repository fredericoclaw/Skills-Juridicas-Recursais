# Wiki Jurídica

Base de conhecimento jurídico em Markdown, mantida por agente de IA no padrão **LLM Wiki**.

Não é um repositório de arquivos para busca. É uma wiki **compilada**: cada fonte nova é lida,
destilada e **integrada** ao que já existe — as remissões já estão feitas, as divergências já estão
sinalizadas, as teses já refletem tudo o que foi lido. A consulta navega o que foi construído em
vez de redescobrir tudo a cada pergunta.

## Como usar

1. Abrir o repositório no Claude Code (ou agente equivalente) e, ao lado, no Obsidian.
2. **Ingerir**: entregar a fonte ao agente e pedir a ingestão. Ele lê, discute os pontos-chave,
   escreve a página e propaga o efeito pelas páginas afetadas.
3. **Consultar**: perguntar. O agente localiza pelo `index.md`, responde com citações e marca o
   status de cada afirmação.
4. **Lintar**: periodicamente, `python3 scripts/lint_wiki.py .` — ou pedir a revisão de saúde,
   que soma ao script a checagem semântica.

O regramento completo está em **[CLAUDE.md](CLAUDE.md)**: é ele que faz do agente um mantenedor
disciplinado em vez de um chatbot genérico. Evolua-o conforme o uso real.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `00_Inbox/` | material recebido, ainda não triado |
| `10_Fontes/` | uma página por fonte ingerida |
| `20_Conceitos/` | institutos e categorias jurídicas |
| `30_Normas/` | páginas-síntese de normas, com controle de vigência |
| `40_Precedentes/` | súmulas, temas, IRDR/IAC, julgados |
| `50_Teses/` | argumentos reutilizáveis — o núcleo da wiki |
| `60_Casos/` | casos concretos e o que eles ensinaram |
| `90_Atlas/` | páginas transversais |
| `_templates/` | modelos de página |
| `raw/` | **originais imutáveis** — o agente só lê |

`index.md` cataloga o que existe; `log.md` registra o que foi feito e quando.

## Duas regras que sustentam o resto

**`raw/` é imutável.** Afirmação que não se rastreia até `raw/` (ou até consulta externa marcada
como tal) não é conhecimento.

**Nada de citação de memória.** Norma, súmula, tema ou julgado só entram se estiverem na fonte.
O que falta conferir fica marcado `[CONFIRMAR]` — deixar o marcador é o comportamento certo.
O material aqui é insumo de trabalho, não fonte oficial: **confira no repositório do tribunal antes
de usar em peça.**
