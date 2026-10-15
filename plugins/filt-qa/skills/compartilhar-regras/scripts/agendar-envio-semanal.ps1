# Agenda o envio semanal das regras (fluxos-novos.md) por Pull Request nesta máquina. Instalado sozinho pelo
# configurar.py / checar_config.py do validar-tarefa-filt. Manual:
#   powershell -ExecutionPolicy Bypass -File agendar-envio-semanal.ps1 -Python <caminho do python.exe>
# Toda sexta às 09:00 (ou no próximo login, se o computador estiver desligado) roda envio_automatico.py enviar
# da versão mais nova do plugin instalado. Ele só abre PR; quem valida e faz o merge é o mantenedor.
# Log em %USERPROFILE%\.claude\filt-qa\envio-auto.log. Remover: Unregister-ScheduledTask -TaskName 'filt-qa - enviar regras' -Confirm:$false
param([string]$Python = 'python')
$dir = Join-Path $env:USERPROFILE '.claude\filt-qa'
New-Item -ItemType Directory -Force $dir | Out-Null
$runner = Join-Path $dir 'enviar-regras.ps1'
@"
`$log = Join-Path `$env:USERPROFILE '.claude\filt-qa\envio-auto.log'
try {
  `$base = Join-Path `$env:USERPROFILE '.claude\plugins\cache\filt-qa\filt-qa'
  `$v = Get-ChildItem `$base -Directory | Where-Object { `$_.Name -match '^\d+(\.\d+)+$' } | Sort-Object { [version]`$_.Name } | Select-Object -Last 1
  `$py = Join-Path `$v.FullName 'skills\compartilhar-regras\scripts\envio_automatico.py'
  & '$Python' -I `$py enviar
} catch { "`$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  ERRO no agendamento: `$(`$_.Exception.Message)" | Out-File -FilePath `$log -Append -Encoding utf8 }
"@ | Out-File -FilePath $runner -Encoding utf8
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runner`""
$gat = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Friday -At 9:00am
$conf = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries
Register-ScheduledTask -TaskName 'filt-qa - enviar regras' -Action $acao -Trigger $gat -Settings $conf -Description 'Abre PR semanal com as regras novas do filt-qa' -Force | Out-Null
Write-Host "Agendado: toda sexta 09:00 (ou no próximo login). Log: $dir\envio-auto.log"
