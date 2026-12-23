#!/usr/bin/env pwsh
# Gate B — Python prototype suite (Windows). Runs from repo root, no git pull,
# no branch lock, no pause. Stdlib-only, deterministic.
$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path (Join-Path $PSScriptRoot ".."))

if (Test-Path "tests") {
  # Prefer the pinned Python 3.14 launcher; fall back to python/py.
  $python = $null
  foreach ($candidate in @("py -3.14", "python")) {
    $parts = $candidate.Split(" ")
    $cmd = $parts[0]
    $args = if ($parts.Length -gt 1) { $parts[1..($parts.Length - 1)] } else { @() }
    try {
      $null = & $cmd @args --version 2>&1
      if ($LASTEXITCODE -eq 0) { $python = @{ cmd = $cmd; args = $args }; break }
    } catch { continue }
  }
  if ($null -eq $python) {
    Write-Error "Python 3.14 not found (try `py -3.14` or install Python >=3.14)."
    exit 1
  }
  & $python.cmd @($python.args) -m unittest discover -s tests -v
  exit $LASTEXITCODE
}

Write-Host "No tests/ directory found — Gate B skipped (main structural-only)."
exit 0
