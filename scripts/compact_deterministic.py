#!/usr/bin/env python3
"""
Operações determinísticas (custo zero de IA) para a skill compactar-para-ia:
  1. --json-to-tsv <arquivo.json> : converte array JSON uniforme para TSV lossless com round-trip check
  2. --clean-pdf <arquivo.txt>    : remove ruído mecânico de extração de PDF (quebras/hifenização/páginas)
  3. --audit --before A --after B : audita perda de números, datas, moedas, URLs, caminhos, negações e exceções

Códigos de saída:
  0 = concluído sem perdas bloqueantes
  1 = auditoria detectou itens ausentes (--audit) ou erro de execução
  2 = argumentos ou entrada inválidos
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path


NUM_RE = re.compile(r"\b\d+(?:[.,]\d+)*(?:%|(?:x|ms|s|kb|mb|gb|mg|ml|meq/l)\b)?", re.IGNORECASE)
DATE_RE = re.compile(r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b\d{4}-\d{2}-\d{2}\b")
CURRENCY_RE = re.compile(r"(?:R\$|USD|US\$|\$|€)\s*\d+(?:[.,]\d+)*", re.IGNORECASE)
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
PATH_RE = re.compile(r"\b(?:[a-zA-Z0-9_.-]+/)+[a-zA-Z0-9_.-]+(?::\d+)?\b")
NEG_EXC_RE = re.compile(
    r"\b(não|nao|nem|sem|nenhum|nenhuma|nunca|proibido|jamais|vedado|nega|salvo\s+se|salvo|exceto|exceção|excecao)\b",
    re.IGNORECASE,
)


def json_to_tsv(path: Path) -> tuple[int, dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw or not all(isinstance(x, dict) for x in raw):
        return 2, {"error": "JSON deve ser uma lista não vazia de objetos planos."}

    headers = list(dict.fromkeys(k for row in raw for k in row.keys()))
    for row in raw:
        for v in row.values():
            if isinstance(v, (dict, list)):
                return 2, {"error": "JSON contém objetos/listas aninhados; achate antes de converter para TSV."}

    buf = io.StringIO()
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(headers)
    sanitized_cells = 0
    normalized_rows = []
    for row in raw:
        vals = []
        norm = {}
        for h in headers:
            s = "" if row.get(h) is None else str(row.get(h))
            if "\t" in s or "\n" in s:
                sanitized_cells += 1
                s = s.replace("\t", " ").replace("\n", " ")
            vals.append(s)
            norm[h] = s
        writer.writerow(vals)
        normalized_rows.append(norm)
    tsv_text = buf.getvalue()

    # Round-trip check (contagem + valores)
    parsed = list(csv.DictReader(io.StringIO(tsv_text), delimiter="\t"))
    if len(parsed) != len(normalized_rows) or any(parsed[i] != normalized_rows[i] for i in range(len(normalized_rows))):
        return 1, {"error": "Falha no round-trip TSV: contagem ou valores divergem."}

    return 0, {"rows": len(raw), "columns": len(headers), "sanitized_cells": sanitized_cells, "tsv": tsv_text}


def clean_pdf_text(path: Path) -> tuple[int, dict]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    cleaned = []
    page_re = re.compile(r"^\s*(?:página|page|pág\.?)\s*\d+(?:\s*(?:de|/)\s*\d+)?\s*$", re.IGNORECASE)
    for line in lines:
        if page_re.match(line):
            continue
        cleaned.append(line.rstrip())

    joined = "\n".join(cleaned)
    # Remove hifenização artificial de quebra de linha (ex.: "informa-\nção" -> "informação")
    joined = re.sub(r"([A-Za-zÀ-ÿ])-\n([a-zà-ÿ])", r"\1\2", joined)
    # Colapsa múltiplas linhas em branco
    joined = re.sub(r"\n{3,}", "\n\n", joined).strip()
    return 0, {
        "chars_before": len(text),
        "chars_after": len(joined),
        "text": joined,
    }


def extract_invariants(text: str) -> dict[str, set[str]]:
    return {
        "dates": set(DATE_RE.findall(text)),
        "currencies": {c.replace(" ", "") for c in CURRENCY_RE.findall(text)},
        "numbers": set(NUM_RE.findall(text)),
        "urls": set(URL_RE.findall(text)),
        "paths": set(PATH_RE.findall(text)),
        "negations_exceptions": {m.lower() for m in NEG_EXC_RE.findall(text)},
    }


def audit_loss(before_path: Path, after_path: Path) -> tuple[int, dict]:
    before_text = before_path.read_text(encoding="utf-8")
    after_text = after_path.read_text(encoding="utf-8")
    b = extract_invariants(before_text)
    a = extract_invariants(after_text)

    missing = {}
    for key in b:
        diff = sorted(b[key] - a[key])
        if diff:
            missing[key] = diff

    passed = len(missing) == 0
    return (0 if passed else 1), {
        "passed": passed,
        "status": "PASS" if passed else "CORRIGIR",
        "missing_invariants": missing,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Executa pré-processamento determinístico (JSON->TSV, limpeza de PDF) e auditoria de perda de invariantes."
    )
    parser.add_argument("--json-to-tsv", help="Converte arquivo JSON plano para TSV lossless.")
    parser.add_argument("--clean-pdf", help="Limpa ruído mecânico de texto extraído de PDF.")
    parser.add_argument("--audit", action="store_true", help="Audita invariantes perdidos entre --before e --after.")
    parser.add_argument("--before", help="Arquivo original para --audit.")
    parser.add_argument("--after", help="Arquivo compactado para --audit.")
    parser.add_argument("--json", action="store_true", help="Emite saída estruturada em JSON (padrão).")
    args = parser.parse_args()

    if args.json_to_tsv:
        p = Path(args.json_to_tsv)
        if not p.is_file():
            print(json.dumps({"error": "Arquivo JSON não encontrado."}, ensure_ascii=False), file=sys.stderr)
            return 2
        code, payload = json_to_tsv(p)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    if args.clean_pdf:
        p = Path(args.clean_pdf)
        if not p.is_file():
            print(json.dumps({"error": "Arquivo de texto não encontrado."}, ensure_ascii=False), file=sys.stderr)
            return 2
        code, payload = clean_pdf_text(p)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    if args.audit:
        if not args.before or not args.after:
            parser.error("--audit exige --before e --after.")
        bp, ap = Path(args.before), Path(args.after)
        if not bp.is_file() or not ap.is_file():
            print(json.dumps({"error": "Arquivo de --before ou --after não encontrado."}, ensure_ascii=False), file=sys.stderr)
            return 2
        code, payload = audit_loss(bp, ap)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    parser.error("Informe --json-to-tsv, --clean-pdf ou --audit.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
