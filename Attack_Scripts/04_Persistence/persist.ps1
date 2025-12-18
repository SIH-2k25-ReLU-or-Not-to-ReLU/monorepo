$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "`nEstablishing persistence mechanism..." -ForegroundColor Green

# Create scheduled task for persistence
Invoke-AtomicTest T1053.005 -TestNumbers 1

Write-Host "Persistence established. Look for scheduled task creation events."
