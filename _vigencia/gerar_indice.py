#!/usr/bin/env python3
"""Gera o índice de vigência do acervo (pasta _vigencia/).

Uso:  python3 -I _vigencia/gerar_indice.py [--raiz CAMINHO]

Lê apenas o cabeçalho YAML de cada norma e grava, em _vigencia/:
  federal-leis.tsv      Leis, LCs, decretos-lei, leis delegadas, ECs, MPs, CF
  federal-decretos.tsv  Decretos federais (numerados e não numerados)
  sc.tsv                Legislação estadual de Santa Catarina (ALESC)
  jurisprudencia.tsv    Súmulas, temas e precedentes (STF, STJ, TST, TNU, TRF4...)
  tratados.tsv          Tratados internalizados
  nucleo.tsv            Núcleo de normas de uso frequente, com o status de cada uma
  estado.json           Contagens e commit de origem desta geração
  historico/AAAA-MM-DD.md  O que mudou desde a geração anterior

Somente biblioteca padrão. Não altera nenhum arquivo fora de _vigencia/.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))

# Ordem de prioridade do status: o que aparece primeiro é o que deve ser lido primeiro.
ORDEM = {
    "VIGENTE_COMPILADA": 0,   # não revogada e texto compilado (com alterações incorporadas)
    "VIGENTE_ANOTADA": 1,     # não revogada, texto anotado da fonte (ALESC)
    "ATIVA": 1,               # precedente/súmula sem registro de cancelamento
    "VIGENTE_ORIGINAL": 2,    # não revogada, mas texto ORIGINAL: pode faltar alteração posterior
    "SEM_INFO": 3,            # a fonte não informa se está revogada
    "NAO_VIGENTE": 4,         # MP convertida, reeditada, rejeitada, sem eficácia, prejudicada
    "CANCELADA": 5,           # súmula/tese cancelada, revogada ou superada
    "REVOGADA": 6,
}

CAMPOS = ["status", "tipo", "numero", "data", "resumo", "versao_texto", "situacao_fonte",
          "baixado_em", "caminho"]

FEDERAL_LEIS = ["leis-ordinarias", "leis-complementares", "leis-delegadas", "decretos-lei",
                "emendas-constitucionais", "medidas-provisorias", "leis-constitucionais"]
FEDERAL_DECRETOS = ["decretos", "decretos-nao-numerados"]


def cabecalho(caminho):
    """Lê o YAML do topo e as primeiras linhas do corpo (para normas sem ementa)."""
    try:
        with open(caminho, "rb") as fh:
            bruto = fh.read(8000).decode("utf-8", "replace")
    except OSError:
        return {}, ""
    if not bruto.startswith("---"):
        return {}, bruto[:400]
    fim = bruto.find("\n---", 3)
    if fim < 0:
        return {}, ""
    dados = {}
    for linha in bruto[3:fim].splitlines():
        if ":" in linha and not linha.startswith((" ", "\t", "-")):
            k, v = linha.split(":", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] == '"':
                v = v[1:-1].replace('\\"', '"')
            dados[k.strip()] = v
    return dados, bruto[fim + 4:]


def resumo_do_corpo(corpo):
    linhas = [l.strip() for l in corpo.splitlines()]
    linhas = [l for l in linhas if l and not l.startswith("#") and not l.startswith(">")]
    # pula a epígrafe ("LEI Nº ..."), fica com a ementa
    if linhas and linhas[0].upper().startswith(("LEI", "DECRETO", "EMENDA", "RESOLU")):
        linhas = linhas[1:]
    return " ".join(linhas[:2])


def limpar(txt, n=220):
    txt = " ".join(str(txt).replace("\t", " ").split())
    return txt if len(txt) <= n else txt[: n - 1] + "…"


def status_lei(h):
    rev = h.get("revogada", "").lower()
    sit = h.get("situacao", "").lower()
    ver = h.get("versao_texto", "").lower()
    if rev == "true" or sit.startswith("revogad"):
        return "REVOGADA"
    if h.get("tipo") == "Medida Provisória":
        if "em vigor" in sit:
            return "VIGENTE_COMPILADA" if "compilada" in ver else "VIGENTE_ORIGINAL"
        if any(p in sit for p in ("convertida", "reeditada", "rejeitada", "sem efic", "prejudicada")):
            return "NAO_VIGENTE"
        # MP sem situação: em regra perdeu eficácia, foi convertida ou reeditada
        return "SEM_INFO"
    if rev == "false":
        if "compilada" in ver:
            return "VIGENTE_COMPILADA"
        if "anotado" in ver:
            return "VIGENTE_ANOTADA"
        return "VIGENTE_ORIGINAL"
    return "SEM_INFO"


def status_juris(h):
    rev = h.get("revogada", "").lower()
    sit = h.get("situacao", "").lower()
    if rev == "true" or any(p in sit for p in ("cancelad", "revogad", "superad")):
        return "CANCELADA"
    if "não verificada" in sit or "nao verificada" in sit:
        return "SEM_INFO"
    return "ATIVA"


def arquivos(pasta):
    for dp, dn, fn in os.walk(pasta):
        dn[:] = sorted(d for d in dn if not d.startswith("_"))
        for f in sorted(fn):
            if f.endswith(".md") and not f.startswith("_"):
                yield os.path.join(dp, f)


def linha(args):
    caminho, raiz, modo = args
    h, corpo = cabecalho(caminho)
    if not h:
        return None
    if modo == "juris":
        st = status_juris(h)
        tipo = f'{h.get("tribunal", "")} {h.get("tipo", "")}'.strip()
    elif modo == "tratado":
        st = "VIGENTE_ORIGINAL"
        tipo = h.get("tipo", "Tratado")
    else:
        st = status_lei(h)
        tipo = h.get("tipo", "")
    resumo = h.get("ementa") or h.get("titulo_indice") or resumo_do_corpo(corpo) or h.get("titulo", "")
    if modo == "tratado":
        resumo = f'{h.get("pais", "")}: {resumo}'
    return {
        "status": st,
        "tipo": tipo,
        "numero": h.get("numero", ""),
        "data": h.get("data", "") or h.get("ano", ""),
        "resumo": limpar(resumo),
        "versao_texto": limpar(h.get("versao_texto", ""), 60),
        "situacao_fonte": limpar(h.get("situacao", "") or h.get("situacao_indice", ""), 90),
        "baixado_em": h.get("baixado_em", ""),
        "caminho": os.path.relpath(caminho, raiz),
    }


def coletar(raiz, pastas, modo, ex):
    tarefas = []
    for p in pastas:
        abs_p = os.path.join(raiz, p)
        if os.path.isdir(abs_p):
            tarefas += [(c, raiz, modo) for c in arquivos(abs_p)]
    linhas = [l for l in ex.map(linha, tarefas, chunksize=500) if l]
    # dentro de cada status/tipo, mais recentes primeiro (sort estável em duas passadas)
    linhas.sort(key=lambda r: r["data"], reverse=True)
    linhas.sort(key=lambda r: (ORDEM.get(r["status"], 9), r["tipo"]))
    return linhas


def gravar(caminho, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS, delimiter="\t", lineterminator="\n",
                           quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writeheader()
        w.writerows(linhas)


def ler(caminho):
    if not os.path.exists(caminho):
        return {}
    with open(caminho, encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
        return {row["caminho"]: row for row in r}


def nucleo(raiz, indices):
    """Cruza a lista curada (nucleo.json) com os índices gerados."""
    with open(os.path.join(AQUI, "nucleo.json"), encoding="utf-8") as fh:
        itens = json.load(fh)
    por_caminho = {}
    for idx in indices:
        por_caminho.update({r["caminho"]: r for r in idx})
    saida = []
    for it in itens:
        r = por_caminho.get(it["caminho"])
        existe = os.path.exists(os.path.join(raiz, it["caminho"]))
        saida.append({
            "area": it["area"],
            "norma": it["norma"],
            "status": r["status"] if r else ("VIGENTE_COMPILADA" if existe and it["caminho"] == "constituicao.md" else "NAO_LOCALIZADA"),
            "versao_texto": r["versao_texto"] if r else ("compilada (texto vigente)" if existe else ""),
            "baixado_em": r["baixado_em"] if r else "",
            "caminho": it["caminho"],
        })
    return saida


def comparar(nome, antes, depois):
    novas = [r for c, r in depois.items() if c not in antes]
    removidas = [r for c, r in antes.items() if c not in depois]
    mudou = [(antes[c], r) for c, r in depois.items()
             if c in antes and (antes[c]["status"] != r["status"]
                                or antes[c]["versao_texto"] != r["versao_texto"]
                                or antes[c]["baixado_em"] != r["baixado_em"])]
    return {"indice": nome, "novas": novas, "removidas": removidas, "mudou": mudou}


def substituir(texto, marca, conteudo):
    ini, fim = f"<!-- {marca}:INICIO -->", f"<!-- {marca}:FIM -->"
    a, b = texto.index(ini) + len(ini), texto.index(fim)
    return texto[:a] + "\n" + conteudo.rstrip() + "\n" + texto[b:]


def preencher_leia_primeiro(estado, nuc):
    caminho = os.path.join(AQUI, "LEIA-PRIMEIRO.md")
    with open(caminho, encoding="utf-8") as fh:
        texto = fh.read()
    nomes = {"federal-leis.tsv": "Federal (leis)", "federal-decretos.tsv": "Federal (decretos)",
             "sc.tsv": "Santa Catarina", "jurisprudencia.tsv": "Jurisprudência",
             "tratados.tsv": "Tratados"}
    est = [f"Índice gerado em **{estado['gerado_em']}**, sobre o original `ctresb/leis` no commit "
           f"`{estado['commit_upstream'][:12]}`.", "",
           "| Índice | Normas | Vigentes ou ativas | Norma mais recente |", "| --- | ---: | ---: | --- |"]
    for nome, info in estado["indices"].items():
        ps = info["por_status"]
        vig = sum(v for k, v in ps.items() if k.startswith("VIGENTE") or k == "ATIVA")
        est.append(f"| {nomes.get(nome, nome)} | {info['total']:,} | {vig:,} | {info['norma_mais_recente']} |"
                   .replace(",", "."))
    if estado.get("nucleo_nao_localizadas"):
        est += ["", "Núcleo não localizado no acervo: " + "; ".join(estado["nucleo_nao_localizadas"])]
    texto = substituir(texto, "ESTADO", "\n".join(est))
    nl = ["| Área | Norma | Status | Texto | Baixado em | Caminho |", "| --- | --- | --- | --- | --- | --- |"]
    nl += [f"| {n['area']} | {n['norma']} | `{n['status']}` | {n['versao_texto']} | {n['baixado_em']} | `{n['caminho']}` |"
           for n in nuc]
    texto = substituir(texto, "NUCLEO", "\n".join(nl))
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write(texto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=os.path.dirname(AQUI))
    ap.add_argument("--upstream", default="", help="commit de ctresb/leis que este acervo reflete")
    a = ap.parse_args()
    raiz = os.path.abspath(a.raiz)
    hoje = dt.date.today().isoformat()

    grupos = {
        "federal-leis.tsv": ([f"federal/{p}" for p in FEDERAL_LEIS], "lei"),
        "federal-decretos.tsv": ([f"federal/{p}" for p in FEDERAL_DECRETOS], "lei"),
        "sc.tsv": (["estaduais/SC"], "lei"),
        "jurisprudencia.tsv": (["jurisprudencia"], "juris"),
        "tratados.tsv": (["tratados"], "tratado"),
    }
    anterior = {}
    if os.path.exists(os.path.join(AQUI, "estado.json")):
        with open(os.path.join(AQUI, "estado.json"), encoding="utf-8") as fh:
            anterior = json.load(fh)
    estado = {"gerado_em": hoje,
              "commit_upstream": a.upstream or anterior.get("commit_upstream", ""),
              "repositorio_upstream": "https://github.com/ctresb/leis",
              "indices": {}}
    mudancas = []
    gerados = []
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 2))) as ex:
        for nome, (pastas, modo) in grupos.items():
            destino = os.path.join(AQUI, nome)
            antes = ler(destino)
            linhas = coletar(raiz, pastas, modo, ex)
            gravar(destino, linhas)
            gerados.append(linhas)
            cont = {}
            for r in linhas:
                cont[r["status"]] = cont.get(r["status"], 0) + 1
            datas = [r["data"] for r in linhas if len(r["data"]) == 10 and r["data"] <= hoje]
            estado["indices"][nome] = {"total": len(linhas), "por_status": cont,
                                       "norma_mais_recente": max(datas) if datas else ""}
            if antes:
                mudancas.append(comparar(nome, antes, {r["caminho"]: r for r in linhas}))
            print(f"{nome}: {len(linhas)} normas {cont}", file=sys.stderr)

    nuc = nucleo(raiz, gerados)
    with open(os.path.join(AQUI, "nucleo.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(nuc[0].keys()), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(nuc)
    estado["nucleo_nao_localizadas"] = [n["norma"] for n in nuc if n["status"] == "NAO_LOCALIZADA"]
    with open(os.path.join(AQUI, "estado.json"), "w", encoding="utf-8") as fh:
        json.dump(estado, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    preencher_leia_primeiro(estado, nuc)

    # histórico da semana
    os.makedirs(os.path.join(AQUI, "historico"), exist_ok=True)
    nucleo_caminhos = {n["caminho"] for n in nuc}
    out = [f"# Atualização do índice de vigência, {hoje}", "",
           f"Acervo sincronizado com ctresb/leis em `{estado['commit_upstream'][:12]}`", ""]
    if not mudancas:
        out.append("Primeira geração do índice: sem base anterior para comparar.")
    for m in mudancas:
        out.append(f"## {m['indice']}")
        out.append(f"Novas: **{len(m['novas'])}** · status ou texto alterado: **{len(m['mudou'])}**"
                   f" · removidas: **{len(m['removidas'])}**")
        toque = [d for a_, d in m["mudou"] if d["caminho"] in nucleo_caminhos]
        if toque:
            out.append("")
            out.append("Núcleo afetado:")
            out += [f"- `{d['caminho']}`: {d['status']} ({d['versao_texto']})" for d in toque]
        for titulo, lst in (("Novas", m["novas"]), ("Alteradas", [d for _, d in m["mudou"]])):
            if lst:
                out.append("")
                out.append(f"{titulo} (até 40):")
                out += [f"- {r['status']} | {r['tipo']} {r['numero']} ({r['data']}): {r['resumo'][:120]} | `{r['caminho']}`"
                        for r in lst[:40]]
        out.append("")
    with open(os.path.join(AQUI, "historico", f"{hoje}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(json.dumps(estado, ensure_ascii=False))


if __name__ == "__main__":
    main()
