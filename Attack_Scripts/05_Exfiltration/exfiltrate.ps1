$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "`nSimulating data exfiltration..." -ForegroundColor Red

# Exfiltrate data via HTTP POST
Invoke-AtomicTest T1041 -TestNumbers 1

Write-Host "Exfiltration simulation complete. Review network traffic logs."
