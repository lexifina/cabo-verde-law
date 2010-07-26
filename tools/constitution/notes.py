"""Write constituicao/notes.json (the official list of constitutional laws) and its line in constituicao/README.md.

    python -X utf8 tools/constitution/notes.py [--repo .]

The notes are the titles of the constitutional laws of the Republic of 1992 as listed, in order, by the Tribunal
Constitucional (Legislação > Leis Constitucionais, https://www.tribunalconstitucional.cv/index.php/leis-constitucionais/),
items 07 to 11, copied verbatim; each names the law that made a version of the text held in constituicao/.
"""
import json
import os
import sys

SRC = "https://www.tribunalconstitucional.cv/index.php/leis-constitucionais/"
TITLES = [
    ("Constituição (texto original de 1992)", "07 - CONSTITUIÇÃO DA REPÚBLICA de 1992 - Lei Constitucional 1-IV-92 de 25 de setembro"),
    ("Constituição (versão de 1995)", "08 - 1ª Revisão da Constituição de 1992 - Lei Constitucional 1-IV-95 de 13 de Novembro"),
    ("Constituição (versão de 1999, commit 1999-11-23)", "09 - 2ª Revisão da Constituição de 1992 - Lei Constitucional 1-V-99 de 23 de Novembro"),
    ("Artigos 65.º, 153.º e 260.º (commit 2000-02-14)", "10 - Retificação da Lei Constitucional 1-V-99 de 23 de Nov - BO I Serie 14 de Fev 2000"),
    ("Constituição (versão de 2010, commit 2010-05-03)", "11 - 3ª Revisão da Constituição de 1992 - Lei Constitucional 1-VII-2010 de 3 de Maio"),
]
LINE = ("Notas: as leis constitucionais de 1992 a 2010, com os títulos da lista do Tribunal Constitucional: "
        "[notes.json](notes.json).")


def main():
    repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "."
    folder = os.path.join(repo, "constituicao")
    body = {"status": [], "notes": [{"provision": p, "note": n, "source": SRC} for p, n in TITLES]}
    with open(os.path.join(folder, "notes.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(body, f, ensure_ascii=False, indent=2)
        f.write("\n")
    path = os.path.join(folder, "README.md")
    lines = open(path, encoding="utf-8").read().split("\n")
    if LINE not in lines:
        lines[4:4] = [LINE, ""]
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))


if __name__ == "__main__":
    main()
