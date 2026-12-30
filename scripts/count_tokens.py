#!/usr/bin/env python3
"""
Medidor empírico de tokens (o200k_base e cl100k_base) e detector de anti-padrões
para a skill compactar-para-ia.

Códigos de saída:
  0 = medição concluída sem alertas bloqueantes
  1 = erro de execução ou dependência ausente
  2 = argumentos inválidos
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import tiktoken
except ImportError:
    print(
        json.dumps(
            {"error": "Dependência 'tiktoken' ausente. Instale com: pip install tiktoken"},
            ensure_ascii=False,
        ),
        file=sys.stderr,
    )
    sys.exit(1)


ENCODINGS = {
    "o200k_base": tiktoken.get_encoding("o200k_base"),
    "cl100k_base": tiktoken.get_encoding("cl100k_base"),
}

PT_UNACCENTED_RE = re.compile(
    r"\b(nao|voce|entao|tambem|informacoes|configuracao|atencao|padrao|validacao|execucao|producao|excecao|decisao)\b",
    re.IGNORECASE,
)
ALL_CAPS_RE = re.compile(r"\b[A-ZÁÀÂÃÉÈÊÍÏÓÔÕÖÚÇÑ]{4,}\b")


def analyze_text(text: str) -> dict:
    counts = {name: len(enc.encode(text)) for name, enc in ENCODINGS.items()}
    all_caps_words = ALL_CAPS_RE.findall(text)
    pt_unaccented = PT_UNACCENTED_RE.findall(text.lower())
    return {
        "chars": len(text),
        "lines": len(text.splitlines()) if text else 0,
        **counts,
        "warnings": {
            "all_caps_words_count": len(all_caps_words),
            "all_caps_sample": all_caps_words[:5],
            "possible_stripped_pt_accents": sorted(set(pt_unaccented))[:5],
        },
    }


def pct_delta(old: int, new: int) -> float:
    if old == 0:
        return 0.0
    return round(((new - old) / old) * 100, 2)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mede contagem exata de tokens (o200k_base e cl100k_base) antes e depois da compactação para IA."
    )
    parser.add_argument("--before", help="Caminho do arquivo original.")
    parser.add_argument("--after", help="Caminho do arquivo compactado.")
    parser.add_argument("--text", help="Texto único para análise rápida.")
    parser.add_argument("--json", action="store_true", help="Emite saída estruturada em JSON (padrão).")
    args = parser.parse_args()

    if args.text is not None:
        print(json.dumps(analyze_text(args.text), indent=2, ensure_ascii=False))
        return 0

    if not args.before or not args.after:
        parser.error("Informe --before e --after, ou --text.")

    before_path = Path(args.before)
    after_path = Path(args.after)
    if not before_path.is_file() or not after_path.is_file():
        print(
            json.dumps({"error": "Arquivo informado em --before ou --after não encontrado."}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 2

    b = analyze_text(before_path.read_text(encoding="utf-8"))
    a = analyze_text(after_path.read_text(encoding="utf-8"))

    report = {
        "before": b,
        "after": a,
        "delta": {
            "chars_pct": pct_delta(b["chars"], a["chars"]),
            "o200k_base_tokens_saved": b["o200k_base"] - a["o200k_base"],
            "o200k_base_pct": pct_delta(b["o200k_base"], a["o200k_base"]),
            "cl100k_base_tokens_saved": b["cl100k_base"] - a["cl100k_base"],
            "cl100k_base_pct": pct_delta(b["cl100k_base"], a["cl100k_base"]),
        },
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
