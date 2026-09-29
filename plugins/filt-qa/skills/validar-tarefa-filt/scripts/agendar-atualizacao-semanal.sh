#!/usr/bin/env bash
# Linux/WSL: agenda a atualização semanal do plugin filt-qa (segunda 08:30) no crontab do usuário.
# Roda sozinho na primeira execução do skill (configurar.py). Log em ~/.claude/filt-qa/atualizacao.log
set -e
DIR="$HOME/.claude/filt-qa"; mkdir -p "$DIR"
CLAUDE="$(command -v claude || true)"
[ -z "$CLAUDE" ] && { echo "comando claude não encontrado no PATH" >&2; exit 1; }
RUNNER="$DIR/atualizar-plugin.sh"
cat > "$RUNNER" <<EOF
#!/usr/bin/env bash
export PATH="$(dirname "$CLAUDE"):\$PATH"
{ echo "\$(date '+%F %T')  \$("$CLAUDE" plugin marketplace update filt-qa 2>&1 | tr '\n' ' ') \$("$CLAUDE" plugin update filt-qa@filt-qa 2>&1 | tr '\n' ' ')"; } >> "$DIR/atualizacao.log"
EOF
chmod +x "$RUNNER"
LINHA="30 8 * * 1 $RUNNER"
( crontab -l 2>/dev/null | grep -v "atualizar-plugin.sh" ; echo "$LINHA" ) | crontab -
if pgrep -x cron >/dev/null 2>&1 || pgrep -x crond >/dev/null 2>&1; then
  echo "agendada no cron (segunda 08:30)"
else
  echo "agendada no cron (segunda 08:30) — aviso: o serviço cron não está rodando (comum no WSL); as atualizações também chegam ao abrir o Claude Code"
fi
