# Universal Declaration of Human Rights

Reference text: an international instrument named by the Constitution (Artigo 17.º, n.º 3: constitutional rights are interpreted and applied in harmony with the Universal Declaration of Human Rights; English text, as Portuguese is not a United Nations official language). It is not this state's own
legislation; it is held here because the Constitution relies on it.

- Instrument: United Nations General Assembly resolution 217 A (III), adopted at Paris on 10 December 1948.
- Text: the English text published by the United Nations (un.org),
  <https://www.un.org/en/about-us/universal-declaration-of-human-rights>, retrieved 2026-12-10; sha256 of the page `64113e67a49b95a46a7855d95a3b6356f3c3b68a11b8bbc451977d6802ac3a25`.
- Files: `preamble.md`, `art-001.md` to `art-030.md` (one per article, one paragraph per
  line of the source), `closing.md` where the text has a closing clause, and `structure.md` (the part and chapter
  headings, each with the article it precedes). Every line written was checked against the page (59/59).
- Reproduce: `python -X utf8 tools/constitution/intl_texts.py udhr en --repo .`
