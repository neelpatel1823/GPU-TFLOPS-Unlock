# Disables NVIDIA Runtime D3 (RTD3) power management to prevent GPU idle relock

param(
    [switch]$Check,
    [switch]$Undo
)

$ErrorActionPreference = 'Stop'
$ValueName = 'EnableRuntimePowerManagement'

function Say([string]$m)  { Write-Output $m }
function Warn([string]$m) { Write-Output "WARNING: $m" }
function Die([string]$m)  { Write-Output "ERROR: $m"; exit 1 }

$ident = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$admin = (New-Object System.Security.Principal.WindowsPrincipal($ident)).IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $Check -and -not $admin) {
    Die "write modes need an elevated prompt - re-run from an admin PowerShell (or use -Check for the read-only report)"
}

$adapters = @(Get-PnpDevice -Class Display | Where-Object {
    $_.InstanceId -like 'PCI\VEN_10DE*' -and $_.Present
})
if ($adapters.Count -eq 0) {
    Die "no present NVIDIA display adapter found - nothing to do"
}

$changed = 0
foreach ($dev in $adapters) {
    $id = $dev.InstanceId
    $name = $dev.FriendlyName
    $enumPath = "HKLM:\SYSTEM\CurrentControlSet\Enum\$id"
    $driverRel = (Get-ItemProperty -Path $enumPath -ErrorAction SilentlyContinue).Driver
    if (-not $driverRel) {
        Say "SKIP  $name`n      no Driver value under $enumPath (device not started?)"
        continue
    }
    $classKey = "HKLM:\SYSTEM\CurrentControlSet\Control\Class\$driverRel"
    if (-not (Test-Path $classKey)) {
        Say "SKIP  $name`n      driver key $classKey does not exist"
        continue
    }

    $prop = Get-ItemProperty -Path $classKey -ErrorAction SilentlyContinue
    $cur = $prop.$ValueName

    if ($Check) {
        $state = if ($null -eq $cur) { 'absent (driver default: runtime D3 allowed)' }
                 elseif ($cur -eq 0)  { '0 = runtime D3 DISABLED (unlock-retaining shape)' }
                 else { "$cur = runtime D3 enabled (the relock shape)" }
        Say "CHECK $name"
        Say "      driver key : $driverRel"
        Say "      $ValueName = $state"
        continue
    }

    if ($Undo) {
        if ($null -eq $cur) {
            Say "UNDO  $name : $ValueName already absent (driver default) - nothing to do"
            continue
        }
        Remove-ItemProperty -Path $classKey -Name $ValueName
        $after = (Get-ItemProperty -Path $classKey).$ValueName
        if ($null -ne $after) { Die "undo failed on ${classKey}: value still present after removal" }
        Say "UNDO  $name : $ValueName removed (previous value $cur) - driver default restored"
        continue
    }

    if ($null -ne $cur -and $cur -eq 0) {
        Say "OK    $name : $ValueName already 0 - nothing to do"
        continue
    }
    if ($null -ne $cur -and $cur -ne 0) {
        Warn "$name : existing $ValueName = $cur will be overwritten with 0 (note the old value down if you need it back)"
    }
    New-ItemProperty -Path $classKey -Name $ValueName -Value 0 -PropertyType DWord -Force | Out-Null
    $after = (Get-ItemProperty -Path $classKey).$ValueName
    if ($after -ne 0) { Die "write failed on ${classKey}: readback is $after" }
    Say "SET   $name : $ValueName = 0 (readback ok)  [$id]"
    $changed++
}

if ($Check) {
    Say ""
    Say "notes: value 0 = unlock-retaining shape (RTD3 disabled);"
    Say "       absent = driver default, runtime park allowed;"
    Say "       sleep or whole-machine power loss clears the volatile unlock either way."
    exit 0
}
if ($Undo) {
    Say ""
    Say "done - driver default restored on all touched adapters."
    exit 0
}
Say ""
Say "done - $changed adapter(s) changed."
Say "takes effect at the next driver init: reboot (or disable and re-enable the adapter),"
Say "then boot using the USB drive and run the verification benchmark."
Say "re-run this script with -Check after any NVIDIA driver upgrade."
