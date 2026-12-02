#!/usr/bin/env python3
"""Genera el simulacro HTML de un bloque a partir de su banco de test y su solucionario.

Uso:
    python3 simulacro.py "UD3/3.2 Seguridad y rendimiento/3.2.1 HTTPS y control de acceso" 3_2_1 \
        --titulo "servidores web, bloque 3.2.1: HTTPS y control de acceso"

Lee <prefijo>_test.md y <prefijo>_test_sol.md y escribe <prefijo>_simulacro.html usando como plantilla
el simulacro de 3.1.2 (solo cambian el título y la constante ALL_QUESTIONS).
"""
import argparse
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PLANTILLA = BASE_DIR / "UD3/3.1 Configuración de servidores web/3.1.2 Hosts virtuales y redirecciones/3_1_2_simulacro.html"
PREGUNTA_RE = re.compile(r"^\*\*(\d+)\.\*\*\s*(.*?)\n\n((?:- [A-D]\) [^\n]*\n?)+)", re.M | re.S)
SOLUCION_RE = re.compile(r"^\*\*(\d+)\. ([A-D])\)\*\*[^\n]*\n\n(.*?)\n\n(\*Apartado[^\n]*\*)", re.M | re.S)


def aplanar(q: str) -> str:
    """El simulacro no pinta bloques ``` : los pasa a código en línea con los espacios colapsados."""
    return re.sub(r"```\w*\n(.*?)```", lambda m: "`" + re.sub(r"\s+", " ", m.group(1)).strip() + "`", q, flags=re.S).replace("\n\n", " ", 1) if "```" in q else q


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("carpeta")
    ap.add_argument("prefijo")
    ap.add_argument("--titulo", required=True)
    a = ap.parse_args()
    carpeta = BASE_DIR / a.carpeta
    test = (carpeta / f"{a.prefijo}_test.md").read_text(encoding="utf-8")
    sol = (carpeta / f"{a.prefijo}_test_sol.md").read_text(encoding="utf-8")

    soluciones = {int(n): (ord(c) - 65, exp.strip(), ref.strip("*")) for n, c, exp, ref in SOLUCION_RE.findall(sol)}
    preguntas = []
    for n, q, bloque in PREGUNTA_RE.findall(test):
        n = int(n)
        opts = [l[5:].strip() for l in bloque.strip().splitlines()]
        correcta, exp, ref = soluciones[n]
        preguntas.append({"n": n, "q": aplanar(q.strip()), "opts": opts, "correct": correcta, "exp": exp, "ref": ref})
    assert [p["n"] for p in preguntas] == list(range(1, len(preguntas) + 1)), "numeración rota"
    assert len(preguntas) == len(soluciones), "faltan soluciones"

    html = PLANTILLA.read_text(encoding="utf-8")
    html = re.sub(r"^const ALL_QUESTIONS = .*$", lambda m: "const ALL_QUESTIONS = " + json.dumps(preguntas, ensure_ascii=False) + ";", html, flags=re.M)
    html = html.replace("servidores web, bloque 3.1.2: hosts virtuales y redirecciones", a.titulo)
    salida = carpeta / f"{a.prefijo}_simulacro.html"
    salida.write_text(html, encoding="utf-8")
    print(f"OK -> {salida} ({len(preguntas)} preguntas)")


if __name__ == "__main__":
    main()
