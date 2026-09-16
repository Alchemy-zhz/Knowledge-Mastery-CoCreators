[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$InstallArgs
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 (Join-Path $ScriptDir "install.py") @InstallArgs
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python (Join-Path $ScriptDir "install.py") @InstallArgs
} else {
    throw "Python 3.9 or newer is required."
}

exit $LASTEXITCODE
