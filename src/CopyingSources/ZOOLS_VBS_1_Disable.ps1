
[CmdletBinding()]
param()

# Check if running as Administrator
$currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($currentUser)

if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: You need to be in the PE to run this script. If this is seen in the OS, you probably don't need this script anyways." -ForegroundColor Red
    Write-Host ""
    Pause
    exit 1
}


$ErrorActionPreference = "Stop"

$HivePath = "C:\Windows\System32\config\SYSTEM"
$HiveName = "HKLM\OFFSYS"
$RegistryRoot = "Registry::HKEY_LOCAL_MACHINE\OFFSYS"

$HiveLoaded = $false
$OperationSucceeded = $false

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host " Offline VBS Configuration Utility" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Confirmation prompt
Write-Host "This script will:" -ForegroundColor Yellow
Write-Host "  1. Load the offline SYSTEM registry hive."
Write-Host "  2. Detect the current ControlSet."
Write-Host "  3. Disable Virtualization-Based Security (VBS)."
Write-Host "  4. Unload the registry hive."

Write-Host ""

$Confirmation = Read-Host "Do you want to run this? (Y/N)"

if ($Confirmation -notmatch '^(Y|YES)$') {
    Write-Host "`nOperation cancelled. No changes were made." -ForegroundColor Yellow
    exit 0
}

Write-Host "`n[INFO] Starting operation...`n" -ForegroundColor Green

try {
    # Step 1: Verify registry hive exists
    Write-Verbose "Checking offline SYSTEM hive..."

    if (-not (Test-Path -LiteralPath $HivePath)) {
        throw "SYSTEM registry hive not found: $HivePath"
    }

    Write-Host "[OK] SYSTEM hive found." -ForegroundColor Green

    # Step 2: Load offline registry hive
    Write-Host "`n[1/4] Loading offline registry hive..." -ForegroundColor Cyan

    $LoadOutput = & reg.exe load $HiveName $HivePath 2>&1

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to load registry hive. $LoadOutput"
    }

    $HiveLoaded = $true

    Write-Host "[OK] Registry hive loaded." -ForegroundColor Green

    # Step 3: Detect current ControlSet
    Write-Host "`n[2/4] Detecting current ControlSet..." -ForegroundColor Cyan

    $CurrentValue = Get-ItemProperty `
        -Path "$RegistryRoot\Select" `
        -Name Current

    $CurrentNumber = [int]$CurrentValue.Current

    if ($CurrentNumber -lt 1) {
        throw "Invalid ControlSet value: $CurrentNumber"
    }

    $ControlSet = "ControlSet{0:D3}" -f $CurrentNumber

    Write-Host "[INFO] Current ControlSet: $ControlSet" -ForegroundColor Yellow

    # Step 4: Disable VBS
    Write-Host "`n[3/4] Disabling VBS..." -ForegroundColor Cyan

    $DeviceGuardPath = "$RegistryRoot\$ControlSet\Control\DeviceGuard"

    if (-not (Test-Path -LiteralPath $DeviceGuardPath)) {
        Write-Host "[INFO] Creating DeviceGuard registry key..." -ForegroundColor Yellow
        New-Item -Path $DeviceGuardPath -Force | Out-Null
    }

    Set-ItemProperty `
        -Path $DeviceGuardPath `
        -Name "EnableVirtualizationBasedSecurity" `
        -Value 0 `
        -Type DWord

    # Verify modification
    $VerifyValue = Get-ItemProperty `
        -Path $DeviceGuardPath `
        -Name "EnableVirtualizationBasedSecurity"

    if ($VerifyValue.EnableVirtualizationBasedSecurity -ne 0) {
        throw "VBS registry verification failed."
    }

    Write-Host "[OK] VBS successfully disabled in registry." -ForegroundColor Green

    $OperationSucceeded = $true
}
catch {
    Write-Host "`n[ERROR] $($_.Exception.Message)" -ForegroundColor Red
}
finally {
    # Always attempt to unload registry hive
    if ($HiveLoaded) {

        Write-Host "`n[4/4] Unloading registry hive..." -ForegroundColor Cyan

        try {
            $UnloadOutput = & reg.exe unload $HiveName 2>&1

            if ($LASTEXITCODE -ne 0) {
                throw "Failed to unload registry hive. $UnloadOutput"
            }

            $HiveLoaded = $false

            Write-Host "[OK] Registry hive unloaded." -ForegroundColor Green
        }
        catch {
            Write-Host "[CRITICAL ERROR] Registry hive could not be unloaded!" -ForegroundColor Red
            Write-Host $_.Exception.Message -ForegroundColor Red
        }
    }
}

Write-Host "`n========================================" -ForegroundColor Cyan

if ($OperationSucceeded -and -not $HiveLoaded) {
    Write-Host "Operation completed successfully!" -ForegroundColor Green
}
else {
    Write-Host "Operation completed with errors." -ForegroundColor Red
}

Write-Host "========================================`n" -ForegroundColor Cyan
