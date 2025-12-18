# Atomic Red Team complete installation and configuration

Write-Host "`nCreating directory structure..." -ForegroundColor Cyan
New-Item -ItemType Directory -Path "C:\AtomicRedTeam" -Force | Out-Null

Write-Host "Cloning main repository..." -ForegroundColor Cyan
git clone https://github.com/redcanaryco/atomic-red-team.git C:\AtomicRedTeam\repo

Write-Host "Copying atomics folder..." -ForegroundColor Cyan
Copy-Item -Path "C:\AtomicRedTeam\repo\atomics" -Destination "C:\AtomicRedTeam\atomics" -Recurse -Force

Write-Host "Downloading Invoke-AtomicRedTeam module..." -ForegroundColor Cyan
git clone https://github.com/redcanaryco/invoke-atomicredteam.git C:\invoke-atomicredteam

Write-Host "Importing PowerShell module..." -ForegroundColor Cyan
Import-Module "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1" -Force

Write-Host "Configuring environment..." -ForegroundColor Cyan
$env:PathToAtomicsFolder = "C:\AtomicRedTeam\atomics"

Write-Host "Testing installation..." -ForegroundColor Yellow
Invoke-AtomicTest T1082 -ShowDetails

Write-Host "`nSetup complete! Ready for attack simulations." -ForegroundColor Green
