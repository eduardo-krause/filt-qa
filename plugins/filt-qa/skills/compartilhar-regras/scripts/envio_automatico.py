"""Envio semanal automático das anotações de ~/.claude/filt-qa/fluxos-novos.md: abre um Pull Request para o mantenedor
validar e fazer o merge. Nunca envia para a master. Roda pelo agendamento (agendar-envio-semanal.ps1/.sh), sem Claude.

uso:
  python envio_automatico.py pendentes   # só lista o que iria no próximo envio (não envia nada)
  python envio_automatico.py enviar      # monta contribuicoes/<login>-<data>.md num branch e abre o PR

- Vai cada linha "- ..." ainda não enviada, agrupada pelo título da seção (ids de tarefa/base tirados do título).
- Linha com dado proibido (id de tarefa, banco, CPF, CNPJ, e-mail, senha, IP, dado do config.json) fica retida:
  não vai e aparece no log como "retida" até a pessoa corrigir a anotação.
- O que foi enviado fica em envio-auto-estado.json (hash de cada linha); a anotação original não é alterada.
- Sem permissão de push/gh: nada é marcado como enviado; o log traz o link de issue preenchida (plano B).
Log: <FILT_QA_HOME>/envio-auto.log
"""
import datetime, hashlib, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('FILT_QA_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'filt-qa')
NOTAS = os.path.join(HOME, 'fluxos-novos.md')
ESTADO = os.path.join(HOME, 'envio-auto-estado.json')
LOG = os.path.join(HOME, 'envio-auto.log')
CONTRIB = os.path.join(HOME, 'contrib-auto')
os.environ['FILT_QA_CONTRIB'] = CONTRIB
sys.path.insert(0, AQUI)
import compartilhar as c  # noqa: E402  (lê FILT_QA_CONTRIB ao importar)


def log(m):
    os.makedirs(HOME, exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {m}\n')


def chave(linha):
    return hashlib.sha1(re.sub(r'\s+', ' ', linha.strip()).encode('utf-8')).hexdigest()


def problema(texto, pessoais):
    for pad, nome in c.PROIBIDOS:
        m = re.search(pad, texto)
        if m:
            return nome
    return 'dado do config.json' if any(v in texto for v in pessoais) else None


def titulo_limpo(t):
    t = re.sub(r'(?i)\b(?:AT:?\s*)?nmtz-\d+\b(?:\s*\([^)]*\))?', '', t)   # "NMTZ-123 (reteste 2)", "AT nmtz-123"
    t = re.sub(r'\(\s*[,;—-]*\s*\)', '', re.sub(r'\(\s*[,;]\s*', '(', re.sub(r'\s*[,;]\s*\)', ')', t)))
    return re.sub(r'\s{2,}', ' ', re.sub(r'^[\s—–-]+|[\s—–-]+$', '', t)).strip() or 'Sem título'


def pendentes():
    if not os.path.exists(NOTAS):
        return [], [], {}
    enviados = set(json.load(open(ESTADO, encoding='utf-8')).get('enviados', [])) if os.path.exists(ESTADO) else set()
    pessoais = c.valores_pessoais()
    secoes, retidas, sec = {}, [], 'Sem título'
    for bruta in open(NOTAS, encoding='utf-8').read().splitlines():
        if bruta.startswith('#'):
            sec = titulo_limpo(bruta.lstrip('#').strip())
            if problema(sec, pessoais):
                sec = 'Sem título'
            continue
        if not bruta.startswith('- ') or chave(bruta) in enviados:
            continue
        p = problema(bruta, pessoais)
        if p:
            retidas.append(f'{p}: {bruta[:100]}')
        else:
            secoes.setdefault(sec, []).append(bruta)
    return secoes, retidas, enviados


def rodar(*args):
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'compartilhar.py'), *args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env=os.environ)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'erro': (r.stdout + r.stderr).strip()[-600:]}


def enviar():
    secoes, retidas, enviados = pendentes()
    for r in retidas:
        log(f'retida (corrigir a anotação para ir no próximo envio) — {r}')
    n = sum(len(v) for v in secoes.values())
    if not n:
        log('nada novo para enviar')
        return
    # cópia própria do envio automático: descarta sobra de uma execução que falhou no meio
    if os.path.isdir(os.path.join(CONTRIB, '.git')):
        for a in (['reset', '-q', '--hard'], ['clean', '-qfd'], ['checkout', '-q', '--detach']):
            subprocess.run(['git', *a], cwd=CONTRIB, capture_output=True)
    prep = rodar('preparar')
    if not prep.get('ok'):
        log(f'ERRO ao preparar: {prep.get("erro")} {prep.get("saida", "")}'.strip())
        return
    hoje = datetime.date.today()
    quem = prep['branch'].split('/', 1)[1].rsplit('-', 2)[0]   # regras/<login>-<aaaammdd>-<hhmm>

    rel = f'contribuicoes/{quem}-{hoje:%Y%m%d}.md'
    arq = os.path.join(CONTRIB, rel)
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    with open(arq, 'w', encoding='utf-8') as f:
        f.write(f'# Envio automático — {quem} — {hoje:%d/%m/%Y}\n\n')
        f.write('> Anotações do fluxos-novos.md ainda não enviadas, como a pessoa escreveu (ids tirados dos títulos).\n'
                '> Mantenedor: antes do merge, integrar cada linha na referência certa (`[fato]` → regras-sistema-filt/referencias; '
                '`[critério]` → Critérios de julgamento; `[regra]` só se veio da pessoa), descartar o que já existe e apagar este arquivo.\n')
        for s, linhas in secoes.items():
            f.write(f'\n## {s}\n' + '\n'.join(linhas) + '\n')
    corpo = os.path.join(HOME, 'envio-auto-corpo.md')
    with open(corpo, 'w', encoding='utf-8') as f:
        f.write(f'## Envio automático semanal\n\n- **Quem:** {quem}\n- **Linhas:** {n} em {len(secoes)} seções\n'
                f'- **Retidas por dado proibido:** {len(retidas)} (ficam na máquina da pessoa)\n- **Arquivo:** `{rel}`\n\n'
                'Revisar e integrar nas referências antes do merge (ver `CONTRIBUINDO.md`, "Envio automático").\n')
    res = rodar('enviar', '--titulo', f'Regras (envio automático): {quem} {hoje:%d/%m}', '--corpo', corpo)
    if res.get('ok') and res.get('pr'):
        enviados.update(chave(l) for v in secoes.values() for l in v)
        json.dump({'enviados': sorted(enviados), 'ultimo_pr': res['pr'], 'em': f'{hoje:%Y-%m-%d}'},
                  open(ESTADO, 'w', encoding='utf-8'), indent=1)
        log(f'PR aberto: {res["pr"]} ({n} linhas)')
    else:
        log(f'NÃO enviado (fica para a próxima): {res.get("erro") or res.get("motivo")} '
            f'{("— plano B: " + res["link_issue"][:300]) if res.get("link_issue") else ""}'.strip())


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    sys.stdout.reconfigure(encoding='utf-8')
    if cmd == 'pendentes':
        s, r, _ = pendentes()
        print(json.dumps({'linhas': sum(len(v) for v in s.values()), 'secoes': {k: len(v) for k, v in s.items()},
                          'retidas': r}, ensure_ascii=False, indent=1))
    elif cmd == 'enviar':
        try:
            enviar()
        except Exception as e:
            log(f'ERRO: {e}')
            sys.exit(1)
    else:
        print(__doc__)
