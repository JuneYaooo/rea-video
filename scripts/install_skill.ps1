<#
.SYNOPSIS
    Native Windows PowerShell installer for rea-video (CLI + AI agent skill junctions).

.DESCRIPTION
    Mirrors scripts/install_skill.sh natively on Windows without requiring Git Bash,
    MSYS2, or cygpath. Compatible with Windows PowerShell 5.1 and PowerShell 7+.

    Features:
    - Preflight checks for ffmpeg and ffprobe (warns with winget hint if missing).
    - Selects Python 3.10-3.14 (preferred for onnxruntime wheels), falling back to
      any Python >= 3.10 with a warning. Override via -PythonBin or $env:PYTHON_BIN.
    - Installs CLI into editable mode (or isolated venv for plugin cache paths) with
      optional [ocr] and [asr] extras.
    - Deduplicates GUI opencv-python pulled in by rapidocr-onnxruntime on Python <= 3.12,
      keeping opencv-python-headless>=4.8,<5.
    - Links skills\rea-video into detected agent homes (~/.claude, ~/.codex, ~/.agents,
      ~/.gemini) using NTFS directory junctions (no administrator rights required).
    - Supports -DryRun and -CheckOnly modes (zero filesystem or package mutations).

.EXAMPLE
    .\install.ps1 -CheckOnly
    Runs Python/FFmpeg/repo/agent-home preflight checks without installing anything.

.EXAMPLE
    .\install.ps1 -DryRun
    Prints every install, dedupe, and junction step without making any changes.

.EXAMPLE
    .\install.ps1 -WithAsr
    Installs rea-video with [ocr,asr] extras and links the skill junction.
#>
[CmdletBinding()]
param(
    [string]$PythonBin = $env:PYTHON_BIN,
    [string]$RepoRoot = '',
    [switch]$WithAsr,
    [switch]$UseVenv,
    [switch]$SkipSkillLinks,
    [switch]$DryRun,
    [switch]$CheckOnly
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$IsReadOnly = ($DryRun.IsPresent -or $CheckOnly.IsPresent)

if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
    $ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    if (Test-Path -LiteralPath (Join-Path $ScriptDir 'pyproject.toml')) {
        $RepoRoot = $ScriptDir
    } else {
        $ParentDir = Split-Path -Parent $ScriptDir
        if (Test-Path -LiteralPath (Join-Path $ParentDir 'pyproject.toml')) {
            $RepoRoot = $ParentDir
        } else {
            $RepoRoot = $ScriptDir
        }
    }
}
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)

function Test-PythonVersion {
    param(
        [string]$Exe,
        [string]$Expr
    )
    try {
        & $Exe -c $Expr 2>$null | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Resolve-PythonCommand {
    param([string]$Requested)

    $Candidates = New-Object System.Collections.Generic.List[string]
    if (-not [string]::IsNullOrWhiteSpace($Requested)) {
        $Candidates.Add($Requested)
    } else {
        foreach ($name in @('python3', 'python3.14', 'python3.13', 'python3.12', 'python3.11', 'python3.10', 'python')) {
            $Candidates.Add($name)
        }
    }

    $PreferredExpr = 'import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)'
    $FallbackExpr  = 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'

    $Resolved = $null
    $Preferred = $false
    foreach ($c in $Candidates) {
        $cmd = Get-Command $c -CommandType Application -ErrorAction SilentlyContinue
        if (-not $cmd) { continue }
        # Skip Windows Store execution alias stub if it fails execution
        if (Test-PythonVersion -Exe $cmd.Source -Expr $PreferredExpr) {
            $Resolved = $cmd.Source
            $Preferred = $true
            break
        }
    }

    if (-not $Resolved) {
        foreach ($c in $Candidates) {
            $cmd = Get-Command $c -CommandType Application -ErrorAction SilentlyContinue
            if (-not $cmd) { continue }
            if (Test-PythonVersion -Exe $cmd.Source -Expr $FallbackExpr) {
                $Resolved = $cmd.Source
                break
            }
        }
    }

    if (-not $Resolved) {
        return $null
    }

    $verStr = (& $Resolved --version 2>&1 | Out-String).Trim()
    $minorStr = (& $Resolved -c 'import sys; print(sys.version_info[1])' 2>$null | Out-String).Trim()
    $majorStr = (& $Resolved -c 'import sys; print(sys.version_info[0])' 2>$null | Out-String).Trim()
    return [pscustomobject]@{
        Path      = $Resolved
        Version   = $verStr
        Major     = [int]$majorStr
        Minor     = [int]$minorStr
        Preferred = $Preferred
    }
}

function Invoke-OpenCvDedupe {
    param(
        [string]$PipPython,
        [bool]$ReadOnly
    )
    if ($ReadOnly) {
        Write-Output "[DRY-RUN] Would check '$PipPython -m pip show opencv-python'; if present, uninstall opencv-python and force-reinstall opencv-python-headless>=4.8,<5 --no-deps"
        return
    }
    & $PipPython -m pip show opencv-python 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Output 'Deduplicating opencv-python -> keeping opencv-python-headless>=4.8,<5...'
        & $PipPython -m pip uninstall -y opencv-python | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw 'Failed to uninstall conflicting opencv-python package.'
        }
        & $PipPython -m pip install --force-reinstall --no-deps 'opencv-python-headless>=4.8,<5'
        if ($LASTEXITCODE -ne 0) {
            throw 'Failed to reinstall opencv-python-headless.'
        }
    }
}

Write-Output '=== rea-video Windows PowerShell Installer ==='
Write-Output ("RepoRoot : {0}" -f $RepoRoot)
if ($CheckOnly) {
    Write-Output 'Mode     : CHECK-ONLY (no changes will be made)'
} elseif ($DryRun) {
    Write-Output 'Mode     : DRY-RUN (no changes will be made)'
} else {
    Write-Output 'Mode     : INSTALL'
}

# 1. Preflight: ffmpeg & ffprobe
$HasFfmpeg  = [bool](Get-Command ffmpeg  -CommandType Application -ErrorAction SilentlyContinue)
$HasFfprobe = [bool](Get-Command ffprobe -CommandType Application -ErrorAction SilentlyContinue)
if ($HasFfmpeg -and $HasFfprobe) {
    Write-Output '[OK] ffmpeg and ffprobe found on PATH.'
} else {
    Write-Warning 'ffmpeg and/or ffprobe not found on PATH. Install via: winget install Gyan.FFmpeg'
}

# 2. Preflight: Python >= 3.10 (prefer 3.10-3.14 for onnxruntime wheels)
$PyInfo = Resolve-PythonCommand -Requested $PythonBin
if (-not $PyInfo) {
    $Msg = 'Python >= 3.10 not found. Install via: winget install Python.Python.3.12 (then pass -PythonBin if needed).'
    if ($CheckOnly) {
        Write-Output ("[MISSING] {0}" -f $Msg)
        exit 1
    }
    throw $Msg
}
Write-Output ("[OK] Python: {0} ({1})" -f $PyInfo.Version, $PyInfo.Path)
if (-not $PyInfo.Preferred) {
    Write-Warning ("{0} is outside tested 3.10-3.14 range; onnxruntime wheels may not exist yet." -f $PyInfo.Version)
}

# 3. Inspect repo layout (plugin cache vs editable checkout)
$HasPyProject = Test-Path -LiteralPath (Join-Path $RepoRoot 'pyproject.toml')
$SkillSource  = Join-Path $RepoRoot 'skills\rea-video'
$HasSkillDir  = Test-Path -LiteralPath $SkillSource
Write-Output ("[INFO] pyproject.toml present: {0}; skills\rea-video present: {1}" -f $HasPyProject, $HasSkillDir)

$NormalizedRoot = $RepoRoot.Replace('\', '/').ToLowerInvariant()
$IsPluginCopy = ($NormalizedRoot -match '/plugins/cache/|/plugins/marketplaces/|/\.tmp/marketplaces/')
$Extras = if ($WithAsr) { 'ocr,asr' } else { 'ocr' }
$InstallEditable = (-not $IsPluginCopy)

$TargetVenv = if ($IsPluginCopy) {
    Join-Path $env:LOCALAPPDATA 'rea-video\venv'
} else {
    Join-Path $RepoRoot '.venv'
}

# 4. Detect agent skill directories
$SkillTargets = New-Object System.Collections.Generic.List[string]
if (-not $SkipSkillLinks -and -not $IsPluginCopy) {
    foreach ($agentDir in @('.claude', '.codex', '.agents', '.gemini')) {
        $homePath = Join-Path $HOME $agentDir
        if (Test-Path -LiteralPath $homePath) {
            $SkillTargets.Add((Join-Path $homePath 'skills'))
        }
    }
    if ($SkillTargets.Count -eq 0) {
        $SkillTargets.Add((Join-Path $HOME '.claude\skills'))
    }
    Write-Output ("[INFO] Agent skill targets: {0}" -f ($SkillTargets -join ', '))
}

if ($CheckOnly) {
    Write-Output '[CHECK-ONLY] Preflight complete. No files or packages were modified.'
    exit 0
}

if (-not $HasPyProject) {
    $ErrMsg = "pyproject.toml not found at '$RepoRoot'. Run this script from the rea-video checkout or pass -RepoRoot <path>."
    if ($DryRun) {
        Write-Output ("[DRY-RUN NOTE] {0}" -f $ErrMsg)
    } else {
        throw $ErrMsg
    }
}

# 5. Install CLI
$TargetSpec = if ($InstallEditable) { "{0}[{1}]" -f $RepoRoot, $Extras } else { "{0}[{1}]" -f $RepoRoot, $Extras }
$PipPython = $PyInfo.Path

if ($UseVenv -or $IsPluginCopy) {
    $VenvPython = Join-Path $TargetVenv 'Scripts\python.exe'
    if ($DryRun) {
        Write-Output ("[DRY-RUN] Would create venv: `"{0}`" -m venv `"{1}`"" -f $PyInfo.Path, $TargetVenv)
        $PipPython = $VenvPython
    } else {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $TargetVenv) | Out-Null
        & $PyInfo.Path -m venv $TargetVenv
        if ($LASTEXITCODE -ne 0) { throw 'Failed to create virtual environment.' }
        $PipPython = $VenvPython
    }
}

$PipArgs = New-Object System.Collections.Generic.List[string]
$PipArgs.Add('-m')
$PipArgs.Add('pip')
$PipArgs.Add('install')
if ($InstallEditable) { $PipArgs.Add('-e') }
$PipArgs.Add($TargetSpec)

if ($DryRun) {
    Write-Output ("[DRY-RUN] Would run: `"{0}`" {1}" -f $PipPython, ($PipArgs -join ' '))
    if ($PyInfo.Major -eq 3 -and $PyInfo.Minor -le 12) {
        Invoke-OpenCvDedupe -PipPython $PipPython -ReadOnly $true
    }
} else {
    & $PipPython @PipArgs
    if ($LASTEXITCODE -ne 0) {
        throw 'pip install failed. Try Python 3.12 via -PythonBin if your Python version lacks onnxruntime wheels.'
    }
    if ($PyInfo.Major -eq 3 -and $PyInfo.Minor -le 12) {
        Invoke-OpenCvDedupe -PipPython $PipPython -ReadOnly $false
    }
}

# 6. Link skill directories via NTFS junction (mirrors install_skill.sh)
if (-not $SkipSkillLinks -and -not $IsPluginCopy) {
    foreach ($dir in $SkillTargets) {
        $dest = Join-Path $dir 'rea-video'
        if ($DryRun) {
            Write-Output ("[DRY-RUN] Would ensure directory '{0}' and create NTFS junction '{1}' -> '{2}'" -f $dir, $dest, $SkillSource)
            continue
        }
        if (-not $HasSkillDir) {
            throw ("Skill source directory not found: {0}" -f $SkillSource)
        }
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        if (Test-Path -LiteralPath $dest) {
            $item = Get-Item -LiteralPath $dest -Force
            $isLink = [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
            if (-not $isLink) {
                Write-Warning ("Skipping '{0}' because it is a real directory (not a junction)." -f $dest)
                continue
            }
            cmd /c rmdir "`"$dest`"" | Out-Null
            if ($LASTEXITCODE -ne 0) {
                throw ("Failed to remove existing junction: {0}" -f $dest)
            }
        }
        New-Item -ItemType Junction -Path $dest -Target $SkillSource | Out-Null
        Write-Output ("[LINKED] {0} -> {1}" -f $dest, $SkillSource)
    }
}

if ($DryRun) {
    Write-Output '[DRY-RUN] Complete. Zero files, packages, or junctions were modified.'
} else {
    Write-Output 'Done. Verify with: rea-video --help'
}
exit 0
