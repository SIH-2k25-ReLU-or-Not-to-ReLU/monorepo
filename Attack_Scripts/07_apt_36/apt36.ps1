<#
  Safe APT36-style advanced simulation
  - Chains Atomic Red Team tests to create realistic telemetry
  - Uses local attacker server for downloads/exfil simulation (set $LocalC2Host)
  - Requires Invoke-AtomicRedTeam module installed and $env:PathToAtomicsFolder set
  - Run as an Administrator in an isolated lab only
#>

# ---------------- Configuration ----------------
$LocalC2Host = "http://10.20.30.37:8000"   # <-- set to your attacker VM's local HTTP server
$AtomicPath = "C:\AtomicRedTeam\atomics"
$InvokeModule = "C:\invoke-atomicredteam\Invoke-AtomicRedTeam.psd1"
$LogFolder = "C:\AtomicRedTeam\simulation_logs"
$MaxSleepSeconds = 60   # max random delay between stages
$FailSafeFile = "$env:TEMP\APT36_SIMULATION_STOP"

# safety: if FailSafeFile exists, abort
if (Test-Path $FailSafeFile) {
    Write-Host "Fail-safe file present ($FailSafeFile). Aborting run." -ForegroundColor Red
    exit 1
}

# ensure atomic module available
if (-not (Test-Path $InvokeModule)) {
    Write-Error "Invoke-AtomicRedTeam module not found at $InvokeModule. Update path and try again."
    exit 1
}
Import-Module $InvokeModule -Force

# ensure atomics path set
$env:PathToAtomicsFolder = $AtomicPath

# prepare log folder
if (-not (Test-Path $LogFolder)) { New-Item -ItemType Directory -Path $LogFolder | Out-Null }
$ts = (Get-Date).ToString("yyyyMMdd_HHmmss")
$runLog = Join-Path $LogFolder "APT36_sim_$ts.log"
Start-Transcript -Path $runLog -Force

# helper: randomized sleep
function Rand-Sleep($max) {
    $s = Get-Random -Minimum 5 -Maximum $max
    Write-Host "Sleeping $s seconds..."
    Start-Sleep -Seconds $s
}

# helper: run test and catch errors
function Run-AtomicSafe($technique, $tests) {
    foreach ($t in $tests) {
        Write-Host "`n---- Running $technique Test #$t ----" -ForegroundColor Cyan
        try {
            Invoke-AtomicTest $technique -TestNumbers $t -Confirm:$false -TimeoutSeconds 240
        } catch {
            Write-Warning "Atomic test $technique #$t failed: $_"
        }
        Rand-Sleep $MaxSleepSeconds
    }
}

# ------------- PHASE 0: Prepare local C2/exfil endpoints -------------
Write-Host "`n== PHASE 0: verify local attacker endpoints ==`n" -ForegroundColor Yellow
Write-Host "Local C2 endpoint set to: $LocalC2Host"
# (Ensure you run a local HTTP server on attacker: `python3 -m http.server 8000` in attacker folder with benign files named used by atomics)

Rand-Sleep $MaxSleepSeconds

# ---------------- PHASE 1: Initial Access (Phishing / Macro) ----------------
Write-Host "`n== PHASE 1: Spearphishing / Macro Execution (T1566.001, T1204.002) ==" -ForegroundColor Magenta
Run-AtomicSafe -technique "T1566.001" -tests @(1)    # spearphish attachment (macro)
Run-AtomicSafe -technique "T1204.002" -tests @(1)    # user execution of malicious file

# ---------------- PHASE 2: Execution & Download Cradle ----------------
Write-Host "`n== PHASE 2: PowerShell Download Cradle & Ingress Transfer (T1059.001, T1105) ==" -ForegroundColor Magenta
# If any Atomic uses a remote URL, they will try to download; ensure your LocalC2Host has files mapped.
# Example: T1059.001 and T1105 tests require network; we prefer local host.
Run-AtomicSafe -technique "T1059.001" -tests @(1,5)  # various PowerShell execution tests
Run-AtomicSafe -technique "T1105" -tests @(1)       # ingress tool transfer (downloads)

# ---------------- PHASE 3: Discovery ----------------
Write-Host "`n== PHASE 3: Reconnaissance (T1082, T1083, T1033) ==" -ForegroundColor Magenta
Run-AtomicSafe -technique "T1082" -tests @(1,7)      # systeminfo, hostname
Run-AtomicSafe -technique "T1083" -tests @(1)        # file/dir discovery
Run-AtomicSafe -technique "T1033" -tests @(1)        # system owner/user discovery

# ---------------- PHASE 4: Privilege Escalation (safe sim) ----------------
Write-Host "`n== PHASE 4: Privilege Escalation (T1548.002) ==" -ForegroundColor Magenta
Run-AtomicSafe -technique "T1548.002" -tests @(1)    # UAC bypass techniques (safe variants)

# ---------------- PHASE 5: Persistence (Scheduled Task / Registry) ----------------
Write-Host "`n== PHASE 5: Persistence (T1053.005, T1060) ==" -ForegroundColor Magenta
Run-AtomicSafe -technique "T1053.005" -tests @(1)    # scheduled task
Run-AtomicSafe -technique "T1060" -tests @(1)       # registry Run keys

# ---------------- PHASE 6: Lateral Movement (SIMULATION only) ----------------
Write-Host "`n== PHASE 6: Lateral Move Simulation (T1021 simulation) ==" -ForegroundColor Magenta
# We DO NOT execute tools like psexec across real hosts. Instead, simulate by running local tests that create logs similar to a lateral exec.
Run-AtomicSafe -technique "T1021" -tests @(1)  # choose safe variant that simulates behavior (read descriptions first)

# ---------------- PHASE 7: C2 / Beaconing Simulation (local-only) ----------------
Write-Host "`n== PHASE 7: C2 Communication Simulation (T1071.001) ==" -ForegroundColor Magenta
# Ensure the local attacker HTTP server has reachable benign endpoints
Run-AtomicSafe -technique "T1071.001" -tests @(1)

# ---------------- PHASE 8: Exfiltration Simulation (T1041) ----------------
Write-Host "`n== PHASE 8: Exfiltration Simulation (T1041) ==" -ForegroundColor Magenta
# NOTE: the Atomic test may POST to example.com; override any remote hosts with LocalC2Host if you want local control.
# Check the Atomic test description and adjust if necessary.
Run-AtomicSafe -technique "T1041" -tests @(1)

# ---------------- FINISH ----------------
Write-Host "`n== APT36-Style Advanced Simulation (SAFE) Completed ==`n" -ForegroundColor Green
Stop-Transcript
