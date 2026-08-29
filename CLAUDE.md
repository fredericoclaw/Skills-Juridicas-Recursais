# CLAUDE.md — Wiki Jurídica

Este repositório é uma **wiki jurídica no padrão LLM Wiki**: uma base de conhecimento em Markdown
que **o agente escreve e mantém**, e que o usuário lê, navega e dirige.

A diferença em relação a um RAG comum: o conhecimento não é redescoberto a cada pergunta. Ele é
**compilado uma vez, na ingestão, e mantido em dia**. As remissões já existem, as divergências já
foram sinalizadas, a tese já reflete tudo o que foi lido.

**Divisão de trabalho.** O usuário cura fontes, dirige a análise e faz as perguntas. O agente faz
todo o resto: ler, resumir, ligar, arquivar, indexar, detectar contradição, manter o índice.
O usuário raramente escreve páginas — se estiver escrevendo, algo está errado no fluxo.

---

## 1. Camadas

| Camada | Onde | Quem escreve |
|---|---|---|
| **Fontes brutas** | `raw/` | Ninguém. **Imutável** — o agente só lê |
| **Wiki** | `10_` a `90_` | **O agente**, integralmente |
| **Schema** | este arquivo | Usuário e agente, em conjunto, ao longo do tempo |

`raw/` é a fonte da verdade. Se uma afirmação da wiki não puder ser rastreada até `raw/` (ou até
uma consulta externa explicitamente marcada como tal), ela não é conhecimento — é palpite.

---

## 2. Estrutura

```
00_Inbox/        material recebido, ainda não triado
10_Fontes/       uma página por fonte ingerida (doutrina, artigo, aula, julgado lido)
20_Conceitos/    institutos e categorias jurídicas (o vocabulário da wiki)
30_Normas/       páginas-síntese de normas, com controle de vigência
40_Precedentes/  súmulas, temas repetitivos/RG, IRDR/IAC, julgados relevantes
50_Teses/        argumentos reutilizáveis: o que se sustenta, com o que se sustenta
60_Casos/        casos concretos: o que foi arguido, o que o tribunal decidiu
90_Atlas/        páginas transversais (mapa, controvérsias, lacunas, vigência)
_templates/      modelos de página
raw/             originais imutáveis
scripts/         ferramental (lint)
index.md         catálogo — o que existe na wiki
log.md           cronologia — o que foi feito e quando
```

**`50_Teses/` é o coração da wiki.** Conceito explica o que uma coisa é; norma e precedente são
insumo; **tese é o que se pode sustentar em juízo, e com o que**. Uma wiki jurídica que só acumula
resumos de leitura não compõe valor — o que compõe é a tese ganhando lastro (ou perdendo) a cada
fonte nova.

### Nomes de arquivo

`kebab-case`, sem acento e sem emoji. Fontes e casos levam data na frente:

- Fonte: `10_Fontes/2026-08-29_nome-curto-da-fonte.md`
- Conceito / tese / norma / precedente: `20_Conceitos/prequestionamento.md`
- Precedente com número: `40_Precedentes/sumula-7-stj.md`, `40_Precedentes/tema-1234-stj.md`
- Caso: `60_Casos/2026-08-29_apelacao-0000000-00.md`

---

## 3. Frontmatter

Toda página da wiki abre com YAML:

```yaml
---
tipo: fonte | conceito | norma | precedente | tese | caso | atlas
titulo: Título legível
status: stub | em-desenvolvimento | maduro | superado
criado: AAAA-MM-DD
atualizado: AAAA-MM-DD
tags: [processo-civil, admissibilidade]
fontes: ["[[2026-08-29_nome-da-fonte]]"]
---
```

Campos adicionais por tipo:

- **norma** → `vigencia: vigente | alterada | revogada | suspensa` · `verificado_em: AAAA-MM-DD`
- **precedente** → `orgao:` · `vinculante: sim | nao` · `situacao: vigente | superado | em-revisao`
- **tese** → `forca: consolidada | controversa | minoritaria | especulativa`
- **caso** → `situacao: ativo | encerrado` · `resultado:`

Regras de YAML que quebram o Obsidian se ignoradas: tags **sem** `#`; wikilink em YAML **sempre
entre aspas**.

---

## 4. Proveniência — a regra que não se quebra

Esta wiki é jurídica. Uma súmula com número trocado, um dispositivo mal citado ou uma tese
atribuída a um tribunal que nunca a firmou contaminam a peça que nascer daqui. Por isso:

1. **Nunca citar de memória.** Norma, súmula, tema, julgado ou número de processo só entram na
   wiki se estiverem em `raw/` ou vierem de consulta externa feita **nesta sessão** — e, nesse
   caso, com a origem registrada na própria página.
2. **Distinguir o status de cada afirmação central**, explicitamente:
   `confirmado` (está na fonte) · `inferido` (conclusão do agente) · `pendente` (falta conferir) ·
   `controverso` (as fontes divergem).
3. **`[CONFIRMAR]`** marca o que exige conferência humana. Nunca preencher a lacuna com
   conhecimento geral travestido de conteúdo da fonte — deixar o marcador é o comportamento certo.
4. **Ementa não é inteiro teor.** Página de precedente construída só sobre ementa diz isso na
   própria página.
5. **Divergência não se resolve em silêncio.** Fontes que se contradizem viram registro em
   `90_Atlas/controversias.md`, com as duas posições e quem sustenta cada uma.

---

## 5. Operações

### 5.1 Ingestão

Entrada de fonte nova. O passo que separa wiki de pasta de resumos é o **5**.

1. **Preservar o original** em `raw/<categoria>/AAAA-MM-DD_slug.ext`, imutável. Texto colado no
   chat vira `.md` datado. Imagens em `raw/assets/`.
2. **Ler a fonte inteira** antes de escrever qualquer coisa.
3. **Discutir antes de escrever**: apresentar 3–6 pontos-chave e perguntar o que enfatizar, o que
   conectar, o que descartar. Ingestão é conversa, não pipeline silencioso.
4. **Escrever a página da fonte** em `10_Fontes/` (`template-fonte`).
5. **Integrar** — onde a wiki ganha valor:
   - conceito novo tocado → página em `20_Conceitos/`, ainda que `stub`;
   - norma ou precedente citado com peso → página própria em `30_Normas/` / `40_Precedentes/`;
   - **tese afetada** → atualizar em `50_Teses/`: a fonte **reforça** ou **enfraquece**? Registrar
     qual das duas, e por quê;
   - divergência com fonte anterior → `90_Atlas/controversias.md`;
   - tema com 3+ fontes convergentes → propor tese própria em `50_Teses/`.
6. **Atualizar transversais**: `90_Atlas/perguntas-abertas.md`, `lacunas.md`,
   `radar-de-vigencia.md` quando couber.
7. **Fechar a navegação**: linha no `index.md`, entrada no `log.md`, `atualizado:` em dia nas
   páginas tocadas.
8. **Resumo de fechamento** em 3–5 linhas: o que entrou, o que mudou, o que ficou pendente.

Uma fonte relevante costuma tocar **5–15 páginas**. Tocou uma só? A integração não foi feita.

### 5.2 Consulta

1. **Ler `index.md` primeiro** — não varrer a wiki às cegas. `grep` complementa o índice, não o
   substitui.
2. Ler as páginas candidatas por inteiro; seguir wikilinks 1–2 saltos quando a pergunta exigir
   cruzamento. Detalhe que só o original tem → ler `raw/` (somente leitura).
3. **Responder com proveniência**: citar as páginas usadas (`[[pagina]]`) e marcar o status de
   cada afirmação central (§4.2). Divergência entre páginas se expõe, não se arbitra em silêncio.
4. **Quando a wiki não basta**: dizer o que falta, registrar em `90_Atlas/lacunas.md` com a
   pergunta que a originou. Conhecimento externo à wiki, se usado, vai marcado como `fora da wiki:`.
5. **Arquivar a resposta durável**: síntese que o usuário vai querer reencontrar (cruzamento de
   fontes, comparação, análise) vira página — tese em `50_Teses/` ou conceito em `20_Conceitos/` —
   com linha no `index.md` e no `log.md`. Consulta pontual não vira página.

### 5.3 Lint

```bash
python3 scripts/lint_wiki.py .
```

Checagens automáticas (somente leitura): wikilinks quebrados · páginas órfãs · frontmatter ausente
ou inválido · páginas fora do `index.md` · `[CONFIRMAR]` pendentes · normas com `verificado_em`
vencido · páginas paradas.

Depois, a revisão que o script não alcança: afirmação superada por fonte mais nova · precedente
possivelmente superado · conceito recorrente sem página · lacuna que já dá para fechar · tese cuja
`forca` não corresponde mais ao lastro que ela tem.

Corrigir **direto** o que é bookkeeping (link quebrado por renomeação óbvia, frontmatter inválido,
linha faltante no índice, `atualizado:` defasado). Só **com confirmação** o que é material (fundir
ou apagar página, marcar tese como superada, alterar `vigencia` ou `situacao`).

Fechar com entrada de `lint` no `log.md`. Cadência sugerida: mensal, ou após rajada de ingestão.

---

## 6. Convenções de escrita

- **Wikilinks generosos** — `[[prequestionamento]]`. Página sem link de entrada é página perdida;
  o lint reclama dela.
- **Fidelidade**: a página reflete a fonte. Discordância do usuário vira nota própria, sinalizada;
  não reescreve o autor.
- **Uma página, um assunto.** Página que precisa de "e" no título provavelmente são duas.
- **Densidade acima de volume.** Resumo que repete a fonte inteira não foi destilado.
- Datas em `AAAA-MM-DD`. Sempre.

---

## 7. Checklist de fechamento

Antes de encerrar qualquer operação de escrita:

- [ ] Original em `raw/`, intacto
- [ ] Frontmatter completo e válido em toda página tocada
- [ ] `atualizado:` em dia
- [ ] Integração feita (§5.1.5) — não só a página nova
- [ ] Wikilinks nos dois sentidos onde fizer sentido
- [ ] Afirmações com status de proveniência; `[CONFIRMAR]` onde falta conferência
- [ ] `index.md` atualizado
- [ ] `log.md` com a entrada do dia
