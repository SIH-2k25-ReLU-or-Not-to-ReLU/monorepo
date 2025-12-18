$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "`nStarting reconnaissance phase..." -ForegroundColor Cyan

# Gather system configuration details
Invoke-AtomicTest T1082 -TestNumbers 1

# Enumerate hostname information
Invoke-AtomicTest T1082 -TestNumbers 7

# Discover files and directories
Invoke-AtomicTest T1083 -TestNumbers 1

Write-Host "Reconnaissance complete. Check logs for detection signatures."
