"""Earlier versions of the Constitution: the original text of 1992 and the text republished in 1995.

    python -X utf8 tools/constitution/history.py [--repo .] [--check-sources] [--commit 1992|1995]

The two versions live in constituicao/1992/ and constituicao/1995/, next to the current text (which is not
touched), with the same file naming: preambulo.md, estrutura.md (parts, titles, chapters and sections with the
first article of each), art-NNN.md (art-316-a.md for Artigo 316º-A), assinatura.md, and a README.md.

Source: the official Boletim Oficial issues as published by the Tribunal Constitucional (Legislação > Leis
Constitucionais). They are image scans without a text layer, so the text was transcribed from them by optical
character recognition, several independent passes per scan, and every word was checked against the scan: words
on which the passes agree, the rest read from the scan image. The checked transcriptions are kept next to this
script (crcv-1992.txt, crcv-1995.txt) with section markers ('== preambulo', '== corpo', '== assinatura');
this script splits them into the per-article files.

--check-sources downloads both scans and compares their sha256 with the values below.
--commit V writes the folder for version V and commits it with the instrument as author, author date noon
(UTC-01:00, Cabo Verde) on the in-force day, committer Lexifina and committer date now. Without --commit the
folders are only written.

1992: Lei Constitucional nº 1/IV/92, de 25 de Setembro (Suplemento ao Boletim Oficial nº 12, I Série,
      25 de Setembro de 1992); its Artigo 3º: "A presente lei entra em vigor na data da sua publicação".
1995: Lei da Revisão Constitucional nº 1/IV/95, de 13 de Novembro (Boletim Oficial nº 39, I Série,
      13 de Novembro de 1995), adding Artigo 316º-A; its Artigo 2º: "A presente emenda constitucional entra
      imediatamente em vigor". The same issue republishes Lei Constitucional nº 1/IV/92 with the whole text of
      the Constitution; constituicao/1995/ is that republished text with Artigo 316º-A in its place.
"""
import hashlib, os, re, subprocess, sys, urllib.request

DL = ('https://www.tribunalconstitucional.cv/wp-admin/admin-ajax.php?juwpfisadmin=false&action=wpfd'
      '&task=file.download&wpfd_category_id=199&wpfd_file_id=')
LIST = 'https://www.tribunalconstitucional.cv/index.php/leis-constitucionais/'
VERSIONS = {
    '1992': dict(
        file_id='3368', sha256='789af320972792c735e4223b675e90696939e7cab97094ea59f393ef03448057', in_force='1992-09-25',
        author='Lei Constitucional nº 1/IV/92', email='lc-1-iv-92@incv.cv.invalid',
        listed='07 - CONSTITUIÇÃO DA REPÚBLICA de 1992 - Lei Constitucional 1-IV-92 de 25 de setembro',
        bo='Suplemento ao Boletim Oficial nº 12, I Série, de 25 de Setembro de 1992',
        kind='constitution',
        subject='CRCV 1992: original text (Lei Constitucional nº 1/IV/92)',
        body='Original text of the Constitution of the Republic of Cabo Verde, approved by Lei Constitucional\n'
             'nº 1/IV/92 (in force on publication, its art. 3), held in constituicao/1992/.'),
    '1995': dict(
        file_id='3371', sha256='a96ed9cf8358502e58b4e62c14fb611375d913164029a47fcea056e83b1b0488', in_force='1995-11-13',
        author='Lei da Revisão Constitucional nº 1/IV/95', email='lrc-1-iv-95@incv.cv.invalid',
        listed='08 - 1ª Revisão da Constituição de 1992 - Lei Constitucional 1-IV-95 de 13 de Novembro',
        bo='Boletim Oficial nº 39, I Série, de 13 de Novembro de 1995',
        kind='amendment',
        subject='CRCV 1995: Artigo 316º-A added (Lei da Revisão Constitucional nº 1/IV/95)',
        body='First revision of the Constitution: adds Artigo 316º-A (in force immediately, its art. 2).\n'
             'The same Boletim Oficial republishes the whole text, held in constituicao/1995/.'),
}
CHECK = {
    '1992': ('322/322 artigos; 29 825 palavras, das quais 29 516 (99,0%) lidas igualmente por duas passagens '
             'independentes de reconhecimento óptico (página inteira e por colunas) e 164 lidas na imagem (incluindo as '
             'palavras divididas em fim de linha em que o texto de 1995 diverge); 145 letras '
             'de alínea, em itálico, repostas pela ordem da lista e conferidas na imagem. Ortografia do Boletim '
             'mantida (por exemplo "exercicio", "fôr"); a numeração das partes também ("PARTE V" duas vezes, '
             'seguida de "PARTE VI"). A página 18 da digitalização repete a página 17 e foi ignorada. '
             'Na comparação com a republicação de 1995 foram corrigidas mais 63 leituras (por exemplo "É" lido "E" em 15 '
             'parágrafos, "A plataforma", "f) A independência", letras de alínea), cada uma conferida na imagem de 1992.'),
    '1995': ('323/323 artigos (os 322 de 1992 e o Artigo 316º-A, impresso no seu lugar como "Artigo 316-A"); 29 662 palavras, das quais 29 316 (98,8%) lidas igualmente por pelo menos duas de três passagens independentes de reconhecimento óptico (página inteira e duas por colunas); as restantes, em 285 pontos, foram comparadas com o texto de 1992 conferido: 174 lidas na imagem de 1995, 111 são letras de alínea em itálico, numerais de títulos e palavras coladas pelo reconhecimento, iguais ao texto de 1992. A republicação foi transcrita tal como impressa, com as suas gralhas (por exemplo "Independância", "governoção", "após e entrada", "Tribunal da Contas"); difere de 1992 também no artigo 8º ("dez estrelas", "em dois grupos de cinco") e no artigo 319º ("Conselho da Magistratura"). A comparação não distingue maiúsculas de minúsculas.'),
}

HEAD = re.compile(r"^(PARTE|TÍTULO|TITULO|CAPÍTULO|CAPITULO|SECÇÃO)\b")
ART = re.compile(r'^Artigo (\d+)º?(?:-([A-Z]))?$')
PSTART = re.compile(r'^(\d+\.|[a-z]\)|[A-Z]\))\s')


def paras(lines):
    out = []
    for ln in lines:
        if out and not PSTART.match(ln) and not (re.search(r'[.;:]$', out[-1]) and ln[:1].isupper()):
            out[-1] += ' ' + ln
        else:
            out.append(ln)
    return out


def split(text):
    """Transcription -> {filename: content}."""
    parts, sec = {}, None
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith('== '):
            sec = ln[3:].strip(); parts[sec] = []; continue
        parts[sec].append(ln)
    files = {'preambulo.md': '# Preâmbulo\n' + '\n'.join(paras(parts['preambulo'])) + '\n'}
    if parts.get('assinatura'):
        files['assinatura.md'] = '\n'.join(parts['assinatura']) + '\n'
    struct, arts, cur = [], {}, None
    body, i = parts['corpo'], 0
    while i < len(body):
        ln = body[i]
        if HEAD.match(ln):
            j, title = i + 1, []
            while j < len(body) and not ART.match(body[j]) and not HEAD.match(body[j]):
                title.append(body[j]); j += 1
            struct.append([ln + (' – ' + ' '.join(title) if title else ''), None])
            i = j; continue
        m = ART.match(ln)
        if m:
            num, suf = int(m.group(1)), m.group(2)
            label = f'Artigo {num}º' + (f'-{suf}' if suf else '')
            cur = f'art-{num:03d}' + (f'-{suf.lower()}' if suf else '') + '.md'
            if cur in arts:
                raise SystemExit('duplicate ' + cur)
            i += 1
            title = ''
            if i < len(body) and body[i].startswith('('):
                t = [body[i]]
                while not t[-1].endswith(')'):
                    i += 1; t.append(body[i])
                title = ' ' + ' '.join(t); i += 1
            for s in struct:
                if s[1] is None:
                    s[1] = label
            arts[cur] = ['# ' + label + title]
            continue
        arts[cur].append(ln)
        i += 1
    for k, v in arts.items():
        files[k] = v[0] + '\n' + '\n'.join(paras(v[1:])) + '\n'
    files['estrutura.md'] = '\n'.join(s[0] + (f' [{s[1]}]' if s[1] else '') for s in struct) + '\n'
    return files


def readme(v, files):
    c = VERSIONS[v]
    n = sum(1 for k in files if k.startswith('art-'))
    title = {'1992': 'texto original de 1992', '1995': 'texto de 1995 (1.ª revisão)'}[v]
    return (f'# Constituição da República de Cabo Verde — {title}\n\n'
            f'- Lei: {c["author"]} ({c["listed"]})\n'
            f'- Publicação: {c["bo"]}; em vigor desde {c["in_force"]}\n'
            f'- Fonte oficial: {DL}{c["file_id"]} (lista: <{LIST}>), digitalização do Boletim Oficial\n'
            f'- sha256 da digitalização: {c["sha256"]}\n'
            f'- Artigos: {n}\n'
            f'- Verificação: {CHECK[v]}\n\n'
            'Texto transcrito da digitalização oficial (reconhecimento óptico em várias passagens, '
            'cada palavra conferida com a imagem). O texto em vigor está em [../](../README.md).\n')


def write(repo, v):
    here = os.path.dirname(os.path.abspath(__file__))
    text = open(os.path.join(here, f'crcv-{v}.txt'), encoding='utf-8').read()
    files = split(text)
    files['README.md'] = readme(v, files)
    od = os.path.join(repo, 'constituicao', v)
    os.makedirs(od, exist_ok=True)
    for k, val in files.items():
        with open(os.path.join(od, k), 'w', encoding='utf-8', newline='\n') as f:
            f.write(val)
    return files


def commit(repo, v):
    c = VERSIONS[v]
    msg = (f'{c["subject"]}\n\n{c["body"]}\n\nIn-force: {c["in_force"]}\nSource: {DL}{c["file_id"]}\n'
           f'Kind: {c["kind"]}\n')
    env = dict(os.environ, GIT_AUTHOR_NAME=c['author'], GIT_AUTHOR_EMAIL=c['email'],
               GIT_AUTHOR_DATE=f'{c["in_force"]}T12:00:00-01:00')
    env.pop('GIT_COMMITTER_DATE', None)
    g = ['git', '-C', repo, '-c', 'user.name=Lexifina', '-c', 'user.email=cabo-verde-law@lexifina.com']
    subprocess.run(g + ['add', f'constituicao/{v}', 'tools/constitution/history.py',
                            f'tools/constitution/crcv-{v}.txt'], check=True)
    subprocess.run(g + ['commit', '-q', '-F', '-'], input=msg.encode('utf-8'), env=env, check=True)


def main():
    a = sys.argv[1:]
    repo = a[a.index('--repo') + 1] if '--repo' in a else '.'
    if '--check-sources' in a:
        for v, c in VERSIONS.items():
            data = urllib.request.urlopen(DL + c['file_id'], timeout=120).read()
            h = hashlib.sha256(data).hexdigest()
            print(v, 'ok' if h == c['sha256'] else 'MISMATCH ' + h)
    if '--commit' in a:
        v = a[a.index('--commit') + 1]
        write(repo, v)
        commit(repo, v)
    else:
        for v in VERSIONS:
            print(v, sum(1 for k in write(repo, v) if k.startswith('art-')), 'articles')


if __name__ == '__main__':
    main()
