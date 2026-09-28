"""Primeira execução: prepara a máquina da pessoa para o validador (roda sozinho, sem ela precisar digitar comando).
uso: python configurar.py            -> faz o que der automaticamente e imprime um JSON com o resultado
O que faz:
  1. confere Node.js, npm e Git (se faltar, informa o id do winget para instalar)
  2. instala pymysql e pypdf no Python, se faltarem
  3. instala o Playwright + Chromium + ffmpeg na pasta pessoal (~/.claude/filt-qa) e descobre os caminhos
  4. cria ~/.claude/filt-qa/config.json a partir do modelo e preenche o que não é pessoal (caminhos, pastas)
  5. agenda no Windows a atualização semanal do plugin (segunda 08:30)
  6. devolve a lista dos dados pessoais que ainda faltam (login do ERP, banco...) — esses a IA pede à pessoa
Nunca imprime senha/CPF.
"""
import glob, json, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('FILT_QA_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'filt-qa')
ARQ = os.path.join(HOME, 'config.json')
EXEMPLO = os.path.normpath(os.path.join(AQUI, '..', '..', '..', 'config.example.json'))
os.makedirs(HOME, exist_ok=True)
res = {'feito': [], 'faltando_programas': [], 'avisos': []}

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, shell=isinstance(cmd, str), **kw)

# 1) programas
for prog, winget in [('node', 'OpenJS.NodeJS.LTS'), ('npm', 'OpenJS.NodeJS.LTS'), ('git', 'Git.Git')]:
    if not shutil.which(prog):
        res['faltando_programas'].append({'programa': prog, 'instalar': f'winget install --id {winget} -e --accept-source-agreements --accept-package-agreements'})

# 2) bibliotecas Python
falt_py = []
for mod in ['pymysql', 'pypdf']:
    try: __import__(mod)
    except ImportError: falt_py.append(mod)
if falt_py:
    r = run([sys.executable, '-m', 'pip', 'install', '-q', *falt_py])
    (res['feito'] if r.returncode == 0 else res['avisos']).append(f'pip install {" ".join(falt_py)}: ' + ('ok' if r.returncode == 0 else r.stderr[-300:]))

# 4a) config a partir do modelo
if not os.path.exists(ARQ):
    shutil.copy(EXEMPLO, ARQ); res['feito'].append('config.json criado a partir do modelo')
cfg = json.load(open(ARQ, encoding='utf-8'))
def vazio(v): return v in (None, '') or (isinstance(v, str) and '<' in v and '>' in v)

# 3) Playwright + navegador + ffmpeg
pw = cfg.setdefault('playwright', {})
nm = pw.get('nodeModules')
if vazio(nm) or not os.path.exists(os.path.join(str(nm), 'playwright')):
    nm = os.path.join(HOME, 'node_modules')
    if not os.path.exists(os.path.join(nm, 'playwright')) and shutil.which('npm'):
        r = run(f'npm install --prefix "{HOME}" playwright --no-fund --no-audit --loglevel=error')
        (res['feito'] if r.returncode == 0 else res['avisos']).append('npm install playwright: ' + ('ok' if r.returncode == 0 else r.stderr[-300:]))
    pw['nodeModules'] = nm.replace('\\', '/')
base_pw = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'ms-playwright')
def acha_chrome(): return sorted(glob.glob(os.path.join(base_pw, 'chromium-*', 'chrome-win*', 'chrome.exe')))
def acha_ffmpeg(): return sorted(glob.glob(os.path.join(base_pw, 'ffmpeg-*', 'ffmpeg-win*.exe')))
if (not acha_chrome() or not acha_ffmpeg()) and os.path.exists(os.path.join(nm, 'playwright', 'cli.js')):
    r = run(['node', os.path.join(nm, 'playwright', 'cli.js'), 'install', 'chromium', 'ffmpeg'])
    (res['feito'] if r.returncode == 0 else res['avisos']).append('playwright install chromium ffmpeg: ' + ('ok' if r.returncode == 0 else r.stderr[-300:]))
if acha_chrome():
    pw['chrome'] = acha_chrome()[-1].replace('\\', '/')
else:
    res['avisos'].append('Chromium do Playwright não encontrado')
if acha_ffmpeg():
    pw['ffmpeg'] = acha_ffmpeg()[-1].replace('\\', '/')
pw.setdefault('cdpPort', 9333)

# 4b) pastas (não pessoais) com padrão
if vazio(cfg.get('saidaRelatorios')):
    cfg['saidaRelatorios'] = os.path.join(os.path.expanduser('~'), 'Downloads').replace('\\', '/')
if vazio(cfg.get('pastaTrabalho')):
    cfg['pastaTrabalho'] = '~/.claude/historico-validacoes'
json.dump(cfg, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
res['feito'].append('caminhos do navegador/ffmpeg e pastas gravados no config.json')

# 5) atualização semanal (Windows)
if os.name == 'nt':
    q = run('schtasks /Query /TN "filt-qa - atualizar plugin"')
    if q.returncode != 0:
        ps1 = os.path.join(AQUI, 'agendar-atualizacao-semanal.ps1')
        r = run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1])
        (res['feito'] if r.returncode == 0 else res['avisos']).append('atualização semanal: ' + ('agendada (segunda 08:30)' if r.returncode == 0 else r.stderr[-300:]))
    else:
        res['feito'].append('atualização semanal já estava agendada')

# 6) o que ainda falta (dados pessoais)
r = run([sys.executable, os.path.join(AQUI, 'checar_config.py')])
try: res['config'] = json.loads(r.stdout)
except Exception: res['config'] = {'erro': r.stdout[-300:]}
res['pronto'] = not res['faltando_programas'] and res['config'].get('ok') is True
print(json.dumps(res, ensure_ascii=False, indent=1))
