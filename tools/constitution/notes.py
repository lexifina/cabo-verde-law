"""Write constituicao/notes.json (the official list of constitutional laws) and its line in constituicao/README.md.

    python -X utf8 tools/constitution/notes.py [--repo .]

The notes are the titles of the constitutional laws of the Republic of 1992 as listed, in order, by the Tribunal
Constitucional (Legislação > Leis Constitucionais, https://www.tribunalconstitucional.cv/index.php/leis-constitucionais/),
items 07 to 11, copied verbatim; each names the law that made a version of the text held in constituicao/.

Status: Articles 294 and 295 (transitional: the Supremo Tribunal de Justiça acts as Tribunal Constitucional "enquanto
o Tribunal Constitucional não for legalmente instalado") are spent since 15 October 2015, the date of the Tribunal's
installation given in its own Declaração da Instalação do TC.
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
OLD_LINE = ("Notas: as leis constitucionais de 1992 a 2010, com os títulos da lista do Tribunal Constitucional: "
            "[notes.json](notes.json).")
LINE = ("Notas: as leis constitucionais de 1992 a 2010, com os títulos da lista do Tribunal Constitucional, e as "
        "disposições transitórias caducadas (artigos 294.º e 295.º): [notes.json](notes.json).")
INSTALL = "https://www.tribunalconstitucional.cv/index.php/declaracao-da-instalacao-do-tc/"
STATUS = [
    {"provision": a, "state": "spent",
     "by": "instalação do Tribunal Constitucional (Declaração da Instalação do TC: \"Aos quinze dias do mês de "
           "outubro de 2015\"); o artigo vigora \"enquanto o Tribunal Constitucional não for legalmente instalado\"",
     "date": "2015-10-15", "source": INSTALL,
     "basis": "own terms; event/date confirmed by Tribunal Constitucional (tribunalconstitucional.cv)"}
    for a in ("Artigo 294.º", "Artigo 295.º")
]


def main():
    repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "."
    folder = os.path.join(repo, "constituicao")
    body = {"status": STATUS, "notes": [{"provision": p, "note": n, "source": SRC} for p, n in TITLES]}
    with open(os.path.join(folder, "notes.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(body, f, ensure_ascii=False, indent=2)
        f.write("\n")
    path = os.path.join(folder, "README.md")
    lines = open(path, encoding="utf-8").read().split("\n")
    if OLD_LINE in lines:
        lines[lines.index(OLD_LINE)] = LINE
    if LINE not in lines:
        lines[4:4] = [LINE, ""]
    if True:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))


if __name__ == "__main__":
    main()
