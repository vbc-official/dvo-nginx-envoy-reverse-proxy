<#
.SYNOPSIS
PowerShell runner for standalone skill repository dvo-nginx-envoy-reverse-proxy.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dvo-nginx-envoy-reverse-proxy'
)

$ErrorActionPreference = 'Stop'
$SkillId = '133'
$SkillSlug = 'dvo-nginx-envoy-reverse-proxy'
$RepoUrl = 'https://github.com/vbc-official/dvo-nginx-envoy-reverse-proxy.git'

$RequiredInputs = @(
    @{ Field = 'Proxy Engine'; Detail = 'Nginx (open-source/Plus) or Envoy Proxy version and deployment mode.' },
    @{ Field = 'Upstream Topology'; Detail = 'Backend host/port or Unix socket, protocol (HTTP/1.1, HTTP/2, gRPC, WebSocket).' },
    @{ Field = 'TLS & Domain Config'; Detail = 'Server names, certificate/key paths, and HSTS/OCSP requirements.' },
    @{ Field = 'Traffic & Abuse Profile'; Detail = 'Max body size, request timeouts, and rate-limit thresholds per IP or route.' }
)
$Checklist = @(
    'Validated Nginx or Envoy configuration with TLS 1.3 and HTTP/2',
    'Upstream keepalive pooling and explicit timeout/buffer settings',
    'Rate-limiting rules on sensitive endpoints and security headers',
    'Zero-error config test (nginx -t / envoy --mode validate) and live curl verification'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Nginx and Envoy Reverse Proxy Tuning, HTTP/2, and TLS 1.3'
            Category = 'Cloud, DevOps & Platform'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
