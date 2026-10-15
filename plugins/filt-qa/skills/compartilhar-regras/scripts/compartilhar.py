"""Compartilha regras novas com a equipe abrindo um Pull Request no repositório do plugin.

uso:
  python compartilhar.py preparar                 # clona/atualiza a cópia de contribuição e cria um branch novo
  python compartilhar.py varrer                   # confere dados pessoais e sintaxe do que mudou (sem enviar)
  python compartilhar.py enviar --titulo "..." --corpo <arquivo.md>   # varre, faz commit, push e abre o PR

A cópia de contribuição fica em <FILT_QA_HOME>/contrib-filt-qa (padrão ~/.claude/filt-qa/contrib-filt-qa),
separada do plugin instalado e de qualquer clone de trabalho. Nunca envia para a branch principal (master): só branch + PR.
Quem revisa e publica é o mantenedor do plugin.
"""
import datetime, getpass, json, os, re, shutil, subprocess, sys, urllib.parse

REPO_URL = 'https://github.com/eduardo-krause/filt-qa.git'
REPO_WEB = 'https://github.com/eduardo-krause/filt-qa'
HOME = os.environ.get('FILT_QA_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'filt-qa')
# FILT_QA_CONTRIB: outra cópia de contribuição (o envio automático usa a dele, sem mexer na do envio manual)
PASTA = os.environ.get('FILT_QA_CONTRIB') or os.path.join(HOME, 'contrib-filt-qa')
ESTADO = PASTA + '-estado.json' if os.environ.get('FILT_QA_CONTRIB') else os.path.join(HOME, 'contrib-estado.json')

# padrões que nunca podem ir para o plugin
PROIBIDOS = [
    (r'NMTZ-\d{3,6}|nmtz-\d{3,6}', 'id de tarefa'),
    (r'CLIENTE_\d{3,}', 'banco de cliente'),
    (r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b', 'CPF'),
    (r'\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b', 'CNPJ'),
    (r'[\w.+-]+@[\w-]+\.[\w.]+', 'e-mail'),
    (r'(?i)(senha|password)\s*[:=]\s*\S+', 'senha'),
    (r'\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b', 'IP/host'),
]


def sai(msg, codigo=1):
    print(json.dumps(msg, ensure_ascii=False, indent=1) if isinstance(msg, dict) else msg)
    sys.exit(codigo)


def git(*args, cwd=PASTA, checar=True):
    r = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if checar and r.returncode != 0:
        sai({'ok': False, 'erro': f'git {" ".join(args)} falhou', 'saida': (r.stderr or r.stdout).strip()[-800:]})
    return r.stdout.strip()


def principal():
    """Branch principal do repositório (origin/HEAD), seja qual for o nome (master; antes era main)."""
    ref = git('symbolic-ref', '-q', '--short', 'refs/remotes/origin/HEAD', checar=False)
    return ref or 'origin/master'


def gh_exe():
    g = shutil.which('gh')
    if not g and os.name == 'nt':
        for c in (r'C:\Program Files\GitHub CLI\gh.exe', os.path.expandvars(r'%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe')):
            if os.path.exists(c):
                g = c
                break
    return g


def gh(*args):
    g = gh_exe()
    if not g:
        return None, 'GitHub CLI (gh) não encontrado'
    r = subprocess.run([g, *args], cwd=PASTA, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return (r.stdout.strip(), None) if r.returncode == 0 else (None, (r.stderr or r.stdout).strip()[-600:])


def login():
    out, _ = gh('api', 'user', '-q', '.login')
    return re.sub(r'[^a-zA-Z0-9-]', '', out or getpass.getuser()).lower() or 'colega'


def identidade():
    """Garante nome/e-mail do git só nesta cópia (sem mexer no global): usa o login do GitHub (e-mail noreply)."""
    if git('config', 'user.name', checar=False) and git('config', 'user.email', checar=False):
        return
    out, _ = gh('api', 'user', '-q', '(.name // .login) + "|" + (.id|tostring) + "|" + .login')
    if out and out.count('|') == 2:
        nome, uid, lg = out.split('|')
        email = f'{uid}+{lg}@users.noreply.github.com'
    else:
        nome, email = getpass.getuser(), f'{getpass.getuser()}@users.noreply.github.com'
    git('config', 'user.name', nome)
    git('config', 'user.email', email)


def valores_pessoais():
    """Strings do config.json da pessoa (credenciais, hosts, bases) — não podem aparecer no que vai para o PR."""
    try:
        cfg = json.load(open(os.path.join(HOME, 'config.json'), encoding='utf-8'))
    except Exception:
        return []
    ignorar = {'uso', 'urlPadrao', 'url', 'cdpPort', 'port', 'somenteLeitura', 'pastaTrabalho', 'nodeModules'}
    vals = []

    def coleta(o, chave=None):
        if isinstance(o, str):
            if len(o) >= 4 and chave not in ignorar and not re.match(r'^(https://|~/|principal|secundario)', o):
                vals.append(o)
        elif isinstance(o, list):
            for x in o:
                coleta(x, chave)
        elif isinstance(o, dict):
            for k, v in o.items():
                coleta(v, k)
    coleta(cfg)
    return vals


def preparar():
    os.makedirs(HOME, exist_ok=True)
    if not os.path.isdir(os.path.join(PASTA, '.git')):
        r = subprocess.run(['git', 'clone', '-q', REPO_URL, PASTA], capture_output=True, text=True)
        if r.returncode != 0:
            sai({'ok': False, 'erro': 'não consegui clonar o repositório (convite aceito? `gh auth login` e `gh auth setup-git` feitos?)', 'saida': r.stderr.strip()[-600:]})
    if git('status', '--porcelain'):
        sai({'ok': False, 'erro': f'a cópia de contribuição tem alterações não enviadas em {PASTA}. Envie (enviar) ou descarte antes de começar outra.'})
    git('fetch', '-q', '--prune', 'origin')
    git('remote', 'set-head', 'origin', '-a', checar=False)
    branch = f'regras/{login()}-{datetime.datetime.now():%Y%m%d-%H%M}'
    git('checkout', '-q', '-B', branch, principal())
    json.dump({'branch': branch, 'criado': datetime.datetime.now().isoformat(timespec='seconds')}, open(ESTADO, 'w', encoding='utf-8'))
    sai({'ok': True, 'pasta': PASTA, 'branch': branch,
         'editar': ['plugins/filt-qa/skills/regras-sistema-filt/referencias/*.md (fatos do sistema)',
                    'plugins/filt-qa/skills/validar-tarefa-filt/SKILL.md → "Critérios de julgamento" (o que é/não é bug)',
                    'plugins/filt-qa/skills/validar-tarefa-filt/referencias/*.md (layout, relatório, produção)']}, 0)


def alterados():
    git('add', '-A')
    return [f for f in git('diff', '--cached', '--name-only', principal()).splitlines() if f]


def varrer(imprimir=True):
    arqs = alterados()
    if not arqs:
        sai({'ok': False, 'erro': 'nada mudou em relação à branch principal — edite os arquivos na pasta de contribuição primeiro', 'pasta': PASTA})
    diff = git('diff', '--cached', '-U0', principal())
    novas = [l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
    achados = []
    pessoais = valores_pessoais()
    for n, l in enumerate(novas, 1):
        for pad, nome in PROIBIDOS:
            m = re.search(pad, l)
            if m:
                achados.append(f'{nome}: "{m.group(0)}" em: {l.strip()[:120]}')
        for v in pessoais:
            if v in l:
                achados.append(f'dado do seu config.json em: {l.strip()[:120]}')
    erros = []
    for a in arqs:
        p = os.path.join(PASTA, a)
        if not os.path.exists(p):
            continue
        if a.endswith('.js'):
            r = subprocess.run(['node', '--check', p], capture_output=True, text=True)
            if r.returncode:
                erros.append(f'{a}: {r.stderr.strip()[:200]}')
        elif a.endswith('.py'):
            r = subprocess.run([sys.executable, '-m', 'py_compile', p], capture_output=True, text=True)
            if r.returncode:
                erros.append(f'{a}: {r.stderr.strip()[:200]}')
        elif a.endswith('.json'):
            try:
                json.load(open(p, encoding='utf-8'))
            except Exception as e:
                erros.append(f'{a}: JSON inválido ({e})')
    if any(a.endswith(('plugin.json', 'marketplace.json')) for a in arqs):
        erros.append('não altere plugin.json/marketplace.json (a versão é do mantenedor)')
    res = {'ok': not achados and not erros, 'arquivos': arqs, 'linhas_novas': len(novas),
           'dados_proibidos': sorted(set(achados)), 'erros': erros}
    if imprimir:
        sai(res, 0 if res['ok'] else 1)
    return res


def enviar(titulo, corpo_arq):
    if not titulo or not corpo_arq or not os.path.exists(corpo_arq):
        sai({'ok': False, 'erro': 'informe --titulo "..." e --corpo <arquivo.md existente>'})
    corpo = open(corpo_arq, encoding='utf-8').read()
    for pad, nome in PROIBIDOS:
        m = re.search(pad, titulo + '\n' + corpo)
        if m:
            sai({'ok': False, 'erro': f'o texto do PR tem {nome}: "{m.group(0)}" — tire antes de enviar'})
    res = varrer(imprimir=False)
    if not res['ok']:
        sai({'ok': False, 'erro': 'bloqueado pela varredura — corrija e rode de novo', **res})
    branch = git('branch', '--show-current')
    if not branch.startswith('regras/'):
        sai({'ok': False, 'erro': f'branch inesperado "{branch}" — rode preparar primeiro'})
    identidade()
    git('commit', '-q', '-m', titulo)
    push = subprocess.run(['git', 'push', '-q', '-u', 'origin', branch], cwd=PASTA, capture_output=True, text=True)
    if push.returncode == 0:
        url, erro = gh('pr', 'create', '--base', principal().split('/', 1)[1], '--head', branch, '--title', titulo, '--body-file', corpo_arq)
        if url:
            sai({'ok': True, 'pr': url, 'branch': branch, 'arquivos': res['arquivos']}, 0)
    else:
        erro = push.stderr.strip()[-400:]
    # sem gh/sem permissão de push: gera uma issue com o texto e o diff para o mantenedor aplicar
    diff = git('show', '--format=', 'HEAD')
    corpo_issue = corpo + '\n\n<details><summary>Alterações</summary>\n\n```diff\n' + diff[:5000] + '\n```\n</details>'
    link = f'{REPO_WEB}/issues/new?' + urllib.parse.urlencode({'title': titulo, 'body': corpo_issue})[:7500]
    salvo = os.path.join(HOME, f'contrib-{branch.replace("/", "_")}.md')
    open(salvo, 'w', encoding='utf-8').write(f'# {titulo}\n\n{corpo_issue}')
    sai({'ok': False, 'pr': None, 'motivo': erro, 'plano_b': 'abrir o link (issue já preenchida) no navegador', 'link_issue': link, 'texto_salvo': salvo})


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    opt = {a[i][2:]: a[i + 1] for i in range(1, len(a) - 1) if a[i].startswith('--')}
    if cmd == 'preparar':
        preparar()
    elif cmd == 'varrer':
        varrer()
    elif cmd == 'enviar':
        enviar(opt.get('titulo'), opt.get('corpo'))
    else:
        sai(__doc__)
