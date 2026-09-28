"""Gera o relatório de validação (HTML + PDF) a partir de um JSON.
uso: python relatorio.py <dados.json> [saida.pdf]

Formato do JSON:
{
 "tarefa": "NMTZ-XXXX", "titulo": "...", "ambiente": "erp-homologacao-nmtz-XXXX", "base": "AT: nmtz-XXXX (CLIENTE_<id>)",
 "data": "23/09/2026",
 "parecer": {"aprovar": false, "texto": "..."},
 "como_testado": ["...", "..."],
 "casos":  [{"id": "1", "origem": "Critério 3.1", "cenario": "...", "esperado": "...", "obtido": "...",
             "status": "OK|FALHOU|BLOQUEADO|NÃO TESTÁVEL", "evidencia": "print.png ou consulta"}],
 "extras": [ mesmo formato — casos ADICIONADOS porque faltava validar (origem = motivo) ],
 "problemas": [{"titulo": "...", "gravidade": "Alta|Média|Baixa", "escopo": "da tarefa|fora da tarefa", "descricao": "texto (aceita HTML simples)"}],
 "pontos_po": ["..."],
 "evidencias": []   ← ignorado: o PDF não leva prints (decisão de 28/09/2026)
}
Regra: parecer "aprovar" só é permitido com todos os casos da tarefa em OK.
"""
import base64, html, json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('FILT_QA_HOME') or os.path.join(os.path.expanduser('~'), '.claude', 'filt-qa')
CFG = json.load(open(os.path.join(HOME, 'config.json'), encoding='utf8'))
CORES = {'OK': '#2e8b3e', 'FALHOU': '#c0392b', 'BLOQUEADO': '#d68910', 'NÃO TESTÁVEL': '#7f8c8d'}

def esc(s):
    return html.escape(str(s or ''))

def badge(s):
    return f'<span class="bd" style="background:{CORES.get(s, "#555")}">{esc(s)}</span>'

def tabela(casos):
    if not casos:
        return '<p><i>Nenhum.</i></p>'
    tr = ''.join(f"<tr><td>{esc(c.get('id'))}</td><td>{esc(c.get('origem'))}</td><td>{esc(c.get('cenario'))}</td>"
                 f"<td>{esc(c.get('esperado'))}</td><td>{esc(c.get('obtido'))}</td><td>{badge(c.get('status'))}</td></tr>" for c in casos)
    return f'<table><tr><th>#</th><th>Origem</th><th>Cenário</th><th>Esperado</th><th>Obtido</th><th>Status</th></tr>{tr}</table>'

def img(e):
    f = e['arquivo']
    if not os.path.exists(f):
        return f'<p><i>(print não encontrado: {esc(f)})</i></p>'
    b = base64.b64encode(open(f, 'rb').read()).decode()
    return f'<figure><img src="data:image/png;base64,{b}"><figcaption>{esc(e.get("legenda"))}</figcaption></figure>'

CSS = """
@page{size:A4;margin:14mm 12mm}
body{font-family:Segoe UI,Arial,sans-serif;font-size:10.5pt;color:#1d2433;line-height:1.4}
h1{font-size:19pt;margin:0 0 2px} h2{font-size:13.5pt;border-bottom:2px solid #8cbf26;padding-bottom:3px;margin-top:22px}
h3{font-size:11.5pt;margin:2px 0 4px} .sub{color:#666;margin-bottom:10px}
.ver{padding:10px 14px;margin:12px 0;font-size:11.5pt;border-left:6px solid}
.ver.nao{border-color:#c0392b;background:#fdecea} .ver.sim{border-color:#2e8b3e;background:#eaf7ec}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:6px 0} th,td{border:1px solid #ccd;padding:4px 6px;vertical-align:top}
th{background:#eef2e6;text-align:left} tr{page-break-inside:avoid} tr:nth-child(even) td{background:#fafbf8}
.bd{color:#fff;padding:1px 6px;border-radius:3px;font-weight:600;font-size:8pt;white-space:nowrap}
.bug{border:1px solid #e3b4ae;background:#fff6f5;padding:8px 12px;margin:8px 0;border-radius:4px;page-break-inside:avoid}
.obs{border:1px solid #e8d9a8;background:#fffbea;padding:8px 12px;margin:8px 0;border-radius:4px;page-break-inside:avoid}
figure{margin:10px 0;page-break-inside:avoid} img{width:100%;border:1px solid #bbb} figcaption{font-size:8.5pt;color:#555;text-align:center}
.pb{page-break-before:always} .res{font-size:10pt;margin:4px 0 8px}
"""

def main():
    dados = json.load(open(sys.argv[1], encoding='utf8'))
    casos = dados.get('casos', [])
    cont = {s: sum(1 for c in casos if c.get('status') == s) for s in CORES}
    todos_ok = casos and cont['OK'] == len(casos)
    par = dados.get('parecer', {})
    aprovar = bool(par.get('aprovar')) and todos_ok
    if par.get('aprovar') and not todos_ok:
        print('AVISO: parecer "aprovar" rebaixado — há casos da tarefa que não estão OK.')
    resumo = ' · '.join(f'{k}: {v}' for k, v in cont.items() if v)
    probs = ''.join(f'<div class="bug"><h3>{esc(p.get("titulo"))} <small>({esc(p.get("gravidade", ""))} · {esc(p.get("escopo", "da tarefa"))})</small></h3>{p.get("descricao", "")}</div>' for p in dados.get('problemas', [])) or '<p><i>Nenhum problema encontrado.</i></p>'
    po = ''.join(f'<div class="obs">{x}</div>' for x in dados.get('pontos_po', [])) or '<p><i>Nenhum.</i></p>'
    # Sem prints no PDF (decisão do usuário em 28/09/2026: só gastam tokens e não ajudam). "evidencias" é ignorado.
    ev = ''
    H = f"""<!doctype html><html lang="pt-br"><head><meta charset="utf-8"><title>{esc(dados['tarefa'])} - Relatório de Testes</title><style>{CSS}</style></head><body>
<h1>{esc(dados['tarefa'])} — Relatório de Testes</h1>
<div class="sub">{esc(dados.get('titulo'))}<br>Ambiente: {esc(dados.get('ambiente'))} · Base: {esc(dados.get('base'))} · Testado em {esc(dados.get('data'))} · Validação pela tela + banco</div>
<div class="ver {'sim' if aprovar else 'nao'}"><b>Parecer: {'APROVAR' if aprovar else 'NÃO APROVAR'}.</b> {esc(par.get('texto'))}</div>
<h2>1. Como foi testado</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in dados.get('como_testado', []))}</ul>
<h2>2. Casos de teste da tarefa</h2><div class="res">{len(casos)} casos — {resumo}</div>{tabela(casos)}
<h2>3. Casos adicionados (faltavam na tarefa)</h2>{tabela(dados.get('extras', []))}
<h2>4. Problemas encontrados</h2>{probs}
<h2>5. Pontos para confirmar com a PO</h2>{po}
{('<h2 class="pb">6. Evidências</h2>' + ev) if ev else ''}
</body></html>"""
    pasta = os.path.dirname(os.path.abspath(sys.argv[1]))
    arq_html = os.path.join(pasta, 'relatorio.html')
    open(arq_html, 'w', encoding='utf8').write(H)
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(CFG['saidaRelatorios'], f"{dados['tarefa']} - Relatorio de Testes.pdf")
    env = dict(os.environ, NODE_PATH=CFG['playwright']['nodeModules'])
    subprocess.run(['node', os.path.join(AQUI, 'topdf.js'), arq_html, saida], check=True, env=env)
    print('PDF:', saida)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
