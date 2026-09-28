# filt-qa — plugin de QA do ERP Filt para o Claude Code

Duas skills:
- **validar-tarefa** — valida uma tarefa NMTZ de ponta a ponta (lê o Jira, monta o plano, executa pela tela no AT, confere no banco, gera o PDF com parecer).
- **regras-sistema-filt** — fluxos de tela e tabelas do banco já confirmados em teste.

## Instalação (uma vez)
1. No Claude Code: `/plugin marketplace add eduardo-krause/filt-qa` e depois `/plugin install filt-qa@filt-qa`.
2. O repositório é **privado**: a máquina precisa estar logada no GitHub com a conta convidada — instale o GitHub CLI (`winget install GitHub.cli`), rode `gh auth login` e depois `gh auth setup-git`.
3. Em `/plugin` → Marketplaces → filt-qa, ligue a **atualização automática** (as novas versões chegam ao abrir o Claude Code).
4. **Atualização semanal garantida** (mesmo sem reabrir o Claude Code): na pasta do repositório clonado, ou baixando só o arquivo, rode uma vez `powershell -ExecutionPolicy Bypass -File agendar-atualizacao-semanal.ps1`. Isso agenda no Windows, toda segunda às 08:30, `claude plugin marketplace update filt-qa` + `claude plugin update filt-qa@filt-qa` (log em `%USERPROFILE%\.claude\filt-qa\atualizacao.log`).
5. Na primeira validação o skill pede seus dados e cria `~/.claude/filt-qa/config.json` (ou crie você mesmo a partir de `plugins/filt-qa/config.example.json` e preencha com os **seus** dados: CPF, senha, banco, bases de teste). Esse arquivo é pessoal e nunca vai para o repositório.
6. Pré-requisitos na máquina: Node.js + Playwright (`npm i playwright` e `npx playwright install chromium`), Python 3 com `pymysql` e `pypdf`.

## Onde ficam os dados de cada pessoa
- `~/.claude/filt-qa/` — config, sessão, gravação e perfil do navegador (mude com a variável `FILT_QA_HOME`).
- `~/.claude/historico-validacoes/NMTZ-<n>/` — prints, vídeos, `dados.json` e scripts de cada tarefa validada.
- `~/Videos/<número da tarefa>/` — cópia dos vídeos de bug.
