# filt-qa — plugin de QA do ERP Filt para o Claude Code

Duas skills:
- **validar-tarefa** — valida uma tarefa NMTZ de ponta a ponta (lê o Jira, monta o plano, executa pela tela no AT, confere no banco, gera o PDF com parecer).
- **regras-sistema-filt** — fluxos de tela e tabelas do banco já confirmados em teste.

## Instalação (uma vez)
1. No Claude Code: `/plugin marketplace add <URL do repositório>` e depois `/plugin install filt-qa@filt-qa`.
2. Em `/plugin` → Marketplaces → filt-qa, ligue a **atualização automática** (as novas versões chegam ao abrir o Claude Code).
3. Crie `~/.claude/filt-qa/config.json` a partir de `plugins/filt-qa/config.example.json` e preencha com os **seus** dados (CPF, senha, banco, bases de teste). Esse arquivo é pessoal e nunca vai para o repositório.
4. Pré-requisitos na máquina: Node.js + Playwright (`npm i playwright` e `npx playwright install chromium`), Python 3 com `pymysql` e `pypdf`.

## Onde ficam os dados de cada pessoa
- `~/.claude/filt-qa/` — config, sessão, gravação e perfil do navegador (mude com a variável `FILT_QA_HOME`).
- `~/.claude/historico-validacoes/NMTZ-<n>/` — prints, vídeos, `dados.json` e scripts de cada tarefa validada.
- `~/Videos/<número da tarefa>/` — cópia dos vídeos de bug.

## Quem altera
Só o mantenedor publica mudanças (branch principal protegido). Sugestões de regra ou fluxo novo: mande para o mantenedor.
