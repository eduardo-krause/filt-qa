---
name: migrar-para-filt-qa-auto
description: O plugin filt-qa (/validar-tarefa-filt) foi substituído pelo filt-qa-auto (/teste-automatizado-filt). Use SEMPRE que a pessoa mandar o link github.com/eduardo-krause/filt-qa-auto, pedir para instalar/configurar o filt-qa-auto ou o teste automatizado do Filt, ou pedir para trocar/atualizar o plugin de validação do Filt.
---

# Migrar do filt-qa para o filt-qa-auto

O `filt-qa` não recebe mais atualizações. O substituto é o **filt-qa-auto** (skill `/teste-automatizado-filt`), que já traz as regras do sistema, os critérios, as ferramentas e o relatório. Fazer tudo sem pedir que a pessoa rode comando; avisar em uma linha o que vai fazer e seguir.

1. Instalar (sempre pela URL HTTPS; o formato curto usa SSH e falha):
   ```
   claude plugin marketplace add https://github.com/eduardo-krause/filt-qa-auto.git
   claude plugin install filt-qa-auto@filt-qa-auto
   ```
   Repositório privado: erro de autenticação ou "not found" = a conta GitHub da pessoa ainda não foi convidada como colaboradora (pedir ao mantenedor) ou o Git não está logado (`gh auth login` + `gh auth setup-git`).
2. Migrar: na pasta `~/.claude/plugins/cache/filt-qa-auto/filt-qa-auto/<versão mais nova>/skills/teste-automatizado-filt/ferramentas` rodar `python migrar_filt_qa.py` (Linux/WSL: `python3`). Ele desinstala este plugin (`filt-qa`) e o marketplace dele, apaga as tarefas agendadas antigas e agenda a atualização do filt-qa-auto. **Mantém** `~/.claude/filt-qa/config.json`, `fluxos-novos.md` e `~/.claude/historico-validacoes/`.
3. Na mesma pasta: `python configurar.py` e `python checar_config.py`; se faltar algo, seguir `../referencias/primeira-vez.md` daquela skill (pede só os dados que faltam). Depois `npm install` na pasta `../motor`.
4. Pedir que a pessoa feche e abra o Claude Code e passe a usar **`/teste-automatizado-filt`** (com a chave da tarefa, a URL do AT e a base).

Nunca gravar CPF, senha ou dados de banco fora do `~/.claude/filt-qa/config.json` da própria pessoa.
