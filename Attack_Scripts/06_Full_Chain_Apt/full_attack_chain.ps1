$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "   FULL APT ATTACK CHAIN SIMULATION" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Phase 1: Initial reconnaissance
Write-Host "[Phase 1] Starting reconnaissance..." -ForegroundColor Cyan
Invoke-AtomicTest T1082 -TestNumbers 1
Start-Sleep -Seconds 2
Invoke-AtomicTest T1082 -TestNumbers 7
Start-Sleep -Seconds 2
Invoke-AtomicTest T1083 -TestNumbers 1
Write-Host "[Phase 1] Reconnaissance complete`n" -ForegroundColor Green

Start-Sleep -Seconds 3

# Phase 2: Privilege escalation
Write-Host "[Phase 2] Attempting privilege escalation..." -ForegroundColor Yellow
Invoke-AtomicTest T1548.002 -TestNumbers 1
Write-Host "[Phase 2] Escalation complete`n" -ForegroundColor Green

Start-Sleep -Seconds 3

# Phase 3: Establishing persistence
Write-Host "[Phase 3] Installing persistence mechanism..." -ForegroundColor Magenta
Invoke-AtomicTest T1053.005 -TestNumbers 1
Write-Host "[Phase 3] Persistence established`n" -ForegroundColor Green

Start-Sleep -Seconds 3

# Phase 4: Data exfiltration
Write-Host "[Phase 4] Exfiltrating data..." -ForegroundColor Red
Invoke-AtomicTest T1041 -TestNumbers 1
Write-Host "[Phase 4] Exfiltration complete`n" -ForegroundColor Green

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "   ATTACK CHAIN SIMULATION FINISHED" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`nReview your SIEM for the complete attack timeline." -ForegroundColor White
