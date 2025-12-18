$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "`nExecuting privilege escalation technique..." -ForegroundColor Yellow

# Bypass user access control via event viewer
Invoke-AtomicTest T1548.002 -TestNumbers 1

Write-Host "Privilege escalation attempt complete. Monitor for UAC bypass artifacts."
