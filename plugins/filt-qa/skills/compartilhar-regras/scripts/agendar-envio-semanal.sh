#!/usr/bin/env bash
# Linux/WSL: agenda o envio semanal das regras por Pull Request (sexta 09:00) no crontab do usuário.
# Instalado sozinho pelo configurar.py / checar_config.py do validar-tarefa-filt. uso: agendar-envio-semanal.sh [python]
# Log em ~/.claude/filt-qa/envio-auto.log
set -e
PY="${1:-$(command -v python3 || command -v python)}"
DIR="$HOME/.claude/filt-qa"; mkdir -p "$DIR"
RUNNER="$DIR/enviar-regras.sh"
cat > "$RUNNER" <<EOF
#!/usr/bin/env bash
export PATH="$PATH"
V=\$(ls -d "\$HOME"/.claude/plugins/cache/filt-qa/filt-qa/*/ 2>/dev/null | sort -V | tail -1)
"$PY" -I "\${V}skills/compartilhar-regras/scripts/envio_automatico.py" enviar
EOF
chmod +x "$RUNNER"
( crontab -l 2>/dev/null | grep -v "enviar-regras.sh" ; echo "0 9 * * 5 $RUNNER" ) | crontab -
echo "envio semanal agendado no cron (sexta 09:00)"
