#!/usr/bin/env python3
"""Lint de saude da wiki juridica. Somente leitura -- nao altera nenhum arquivo.

Uso:  python3 scripts/lint_wiki.py [caminho-da-wiki] [--dias-parado N] [--meses-vigencia N]
"""

import argparse
import datetime as dt
import os
import re
import sys
from collections import defaultdict

PASTAS_WIKI = ("00_Inbox", "10_Fontes", "20_Conceitos", "30_Normas",
               "40_Precedentes", "50_Teses", "60_Casos", "90_Atlas")
TRANSVERSAIS = {"index", "log"}
TIPOS = {"fonte", "conceito", "norma", "precedente", "tese", "caso", "atlas"}

RE_WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
RE_CERCA = re.compile(r"^\s*(```|~~~)", re.M)
RE_INLINE = re.compile(r"`[^`\n]*`")


def sem_codigo(texto):
    """Remove blocos cercados e spans inline: exemplos de formato nao sao links reais."""
    partes, dentro = [], False
    for linha in texto.splitlines():
        if RE_CERCA.match(linha):
            dentro = not dentro
            continue
        if not dentro:
            partes.append(RE_INLINE.sub("", linha))
    return "\n".join(partes)


def carregar(raiz):
    """Devolve {caminho_relativo: (frontmatter, corpo)} das paginas da wiki."""
    paginas = {}
    for pasta in PASTAS_WIKI:
        base = os.path.join(raiz, pasta)
        for dirpath, _, nomes in os.walk(base):
            for nome in sorted(nomes):
                if nome.endswith(".md"):
                    caminho = os.path.join(dirpath, nome)
                    paginas[os.path.relpath(caminho, raiz)] = ler(caminho)
    for nome in ("index.md", "log.md"):
        caminho = os.path.join(raiz, nome)
        if os.path.isfile(caminho):
            paginas[nome] = ler(caminho)
    return paginas


def ler(caminho):
    with open(caminho, encoding="utf-8") as fh:
        texto = fh.read()
    if not texto.startswith("---\n"):
        return {}, texto
    fim = texto.find("\n---", 4)
    if fim == -1:
        return {}, texto
    return parse_yaml(texto[4:fim]), texto[fim + 4:]


def parse_yaml(bloco):
    """Parser deliberadamente raso: chave/valor de primeiro nivel, que e o que o schema usa."""
    dados = {}
    for linha in bloco.splitlines():
        if not linha.strip() or linha.lstrip().startswith("#") or linha.startswith(" "):
            continue
        chave, sep, valor = linha.partition(":")
        if sep:
            dados[chave.strip()] = valor.strip()
    return dados


def slug(caminho):
    return os.path.splitext(os.path.basename(caminho))[0]


def hoje():
    return dt.date.today()


def como_data(valor):
    try:
        return dt.date.fromisoformat(valor.strip().strip('"\''))
    except (ValueError, AttributeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raiz", nargs="?", default=".")
    ap.add_argument("--dias-parado", type=int, default=180)
    ap.add_argument("--meses-vigencia", type=int, default=12)
    args = ap.parse_args()

    raiz = os.path.abspath(args.raiz)
    if not os.path.isfile(os.path.join(raiz, "CLAUDE.md")):
        sys.exit(f"nao parece uma wiki (CLAUDE.md ausente em {raiz})")

    paginas = carregar(raiz)
    por_slug = defaultdict(list)
    for caminho in paginas:
        por_slug[slug(caminho)].append(caminho)

    achados = defaultdict(list)
    entrada = defaultdict(set)

    for caminho, (fm, corpo) in sorted(paginas.items()):
        nome = slug(caminho)

        # -- wikilinks
        for alvo in RE_WIKILINK.findall(sem_codigo(corpo)):
            alvo = alvo.strip()
            if not alvo or alvo.startswith("{{"):
                continue
            if alvo in por_slug:
                entrada[alvo].add(nome)
            else:
                achados["wikilinks quebrados"].append(f"{caminho}: [[{alvo}]]")

        if caminho in ("index.md", "log.md"):
            continue

        # -- frontmatter
        if not fm:
            achados["sem frontmatter"].append(caminho)
            continue

        tipo = fm.get("tipo", "")
        if tipo not in TIPOS:
            achados["frontmatter invalido"].append(f"{caminho}: tipo={tipo or '(vazio)'}")

        atualizado = fm.get("atualizado", "")
        data_at = como_data(atualizado)
        if atualizado and not data_at:
            achados["frontmatter invalido"].append(f"{caminho}: atualizado={atualizado}")
        elif data_at and (hoje() - data_at).days > args.dias_parado:
            achados["paradas"].append(f"{caminho}: atualizado em {data_at}")

        tags = fm.get("tags", "")
        if "#" in tags:
            achados["frontmatter invalido"].append(f"{caminho}: tags com '#'")
        for chave in ("fontes", "titulo"):
            valor = fm.get(chave, "")
            if "[[" in valor and not valor.lstrip().startswith(("[\"", "['", '"', "'")):
                achados["frontmatter invalido"].append(
                    f"{caminho}: wikilink sem aspas em '{chave}'")

        # -- vigencia
        if tipo in ("norma", "precedente"):
            verificado = como_data(fm.get("verificado_em", ""))
            if verificado is None:
                achados["vigencia sem verificacao"].append(caminho)
            elif (hoje() - verificado).days > args.meses_vigencia * 30:
                achados["vigencia vencida"].append(f"{caminho}: verificado em {verificado}")

        # -- pendencias
        n = corpo.count("[CONFIRMAR]")
        if n:
            achados["pendencias [CONFIRMAR]"].append(f"{caminho}: {n}")

    # -- orfas e cobertura do indice
    indice = paginas.get("index.md", ({}, ""))[1]
    no_indice = {a.strip() for a in RE_WIKILINK.findall(sem_codigo(indice))}
    for caminho in sorted(paginas):
        nome = slug(caminho)
        if caminho in ("index.md", "log.md") or nome in TRANSVERSAIS:
            continue
        if not entrada[nome]:
            achados["orfas (sem link de entrada)"].append(caminho)
        if nome not in no_indice:
            achados["fora do index.md"].append(caminho)

    for nome, caminhos in sorted(por_slug.items()):
        if len(caminhos) > 1:
            achados["nomes duplicados"].append(f"{nome}: {', '.join(caminhos)}")

    # -- relatorio
    total = sum(len(v) for v in achados.values())
    print(f"wiki: {raiz}")
    print(f"paginas: {len(paginas)} | achados: {total}\n")
    for categoria in sorted(achados):
        print(f"## {categoria} ({len(achados[categoria])})")
        for item in achados[categoria]:
            print(f"  - {item}")
        print()
    if not total:
        print("nenhum achado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
