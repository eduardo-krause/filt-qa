# Agenda a atualização semanal do plugin filt-qa nesta máquina (rodar UMA vez, no PowerShell do próprio usuário).
# Roda sozinho na primeira execução do skill (configurar.py). Manual: powershell -ExecutionPolicy Bypass -File agendar-atualizacao-semanal.ps1
# Toda segunda-feira às 08:30 (ou no próximo login, se o computador estiver desligado) roda:
#   claude plugin marketplace update filt-qa
#   claude plugin update filt-qa@filt-qa
# Log em %USERPROFILE%\.claude\filt-qa\atualizacao.log. Para remover: Unregister-ScheduledTask -TaskName 'filt-qa - atualizar plugin' -Confirm:$false
$dir = Join-Path $env:USERPROFILE '.claude\filt-qa'
New-Item -ItemType Directory -Force $dir | Out-Null
$runner = Join-Path $dir 'atualizar-plugin.ps1'
@'
$log = Join-Path $env:USERPROFILE '.claude\filt-qa\atualizacao.log'
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $m" | Out-File -FilePath $log -Append -Encoding utf8 }
try {
  $a = claude plugin marketplace update filt-qa 2>&1 | Out-String
  $b = claude plugin update filt-qa@filt-qa 2>&1 | Out-String
  Log ("ok: " + ($a + ' ' + $b).Trim() -replace '\s+', ' ')
} catch { Log "ERRO: $($_.Exception.Message)" }
'@ | Out-File -FilePath $runner -Encoding utf8
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runner`""
$gat = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8:30am
$conf = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries
Register-ScheduledTask -TaskName 'filt-qa - atualizar plugin' -Action $acao -Trigger $gat -Settings $conf -Description 'Atualiza o plugin filt-qa do Claude Code toda semana' -Force | Out-Null
Write-Host "Agendado: toda segunda 08:30 (ou no próximo login). Log: $dir\atualizacao.log"
