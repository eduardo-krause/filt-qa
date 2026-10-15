"""Garante o agendamento do envio semanal de regras (sexta 09:00) nesta máquina; instala se faltar.
Chamado pelo configurar.py e pelo checar_config.py do validar-tarefa-filt (quem já usa o plugin recebe sozinho).
uso: python agendar_envio.py    -> JSON {envio_semanal: 'já agendado' | 'agendado agora' | 'falhou: ...'}"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def garantir():
    try:
        if os.name == 'nt':
            q = subprocess.run('schtasks /Query /TN "filt-qa - enviar regras"', shell=True, capture_output=True)
            if q.returncode == 0:
                return 'já agendado'
            r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                                os.path.join(AQUI, 'agendar-envio-semanal.ps1'), '-Python', sys.executable],
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
        else:
            q = subprocess.run('crontab -l', shell=True, capture_output=True, text=True)
            if 'enviar-regras.sh' in (q.stdout or ''):
                return 'já agendado'
            r = subprocess.run(['bash', os.path.join(AQUI, 'agendar-envio-semanal.sh'), sys.executable],
                               capture_output=True, text=True)
        return 'agendado agora (sexta 09:00)' if r.returncode == 0 else 'falhou: ' + (r.stderr or r.stdout)[-300:].strip()
    except Exception as e:
        return f'falhou: {e}'


if __name__ == '__main__':
    print(json.dumps({'envio_semanal': garantir()}, ensure_ascii=False))
