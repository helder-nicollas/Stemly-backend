# Abre o Stemly para testadores pelo Tailscale Funnel. Ctrl+C fecha tudo.
# Com -LocalOnly, sobe do mesmo jeito, mas só este computador acessa.
param([switch]$LocalOnly)

$ErrorActionPreference = "Stop"
$backend = Split-Path $PSScriptRoot
$frontend = Join-Path (Split-Path $backend) "Stemly-frontend"
$bin = Join-Path $backend ".venv\Scripts"
$logs = Join-Path $backend "logs"
$processes = @()
$dockerTried = $false
$funnelTried = $false

function Assert-Success([string]$step) {
    if ($LASTEXITCODE -ne 0) { throw "Falhou: $step" }
}

function Start-Part([string]$name, [string]$program, [string[]]$arguments) {
    Start-Process (Join-Path $bin $program) $arguments -PassThru -WindowStyle Hidden `
        -WorkingDirectory $backend `
        -RedirectStandardOutput (Join-Path $logs "$name.out.log") `
        -RedirectStandardError (Join-Path $logs "$name.err.log")
}

Push-Location $backend
$console = Add-Type -PassThru -Namespace Stemly -Name Console -MemberDefinition @'
[DllImport("kernel32.dll")]
public static extern bool SetConsoleCtrlHandler(IntPtr handler, bool ignore);
'@

try {
    # Uma API ou um worker já ligado usaria os endereços de localhost.
    if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) {
        throw "A porta 8000 está em uso. Feche a API e os workers antes."
    }

    if ($LocalOnly) {
        $url = "http://localhost:8080"
    }
    else {
        # Um terminal aberto antes da instalação ainda não conhece o comando.
        $env:Path += ";$env:ProgramFiles\Tailscale"
        if (-not (Get-Command tailscale -ErrorAction SilentlyContinue)) {
            throw "Instale o Tailscale e entre na sua conta antes."
        }
        $status = tailscale status --json | Out-String | ConvertFrom-Json
        if ($status.BackendState -ne "Running") { throw "Conecte o Tailscale antes." }
        $url = "https://" + $status.Self.DNSName.TrimEnd(".")
    }

    npm --prefix $frontend run build
    Assert-Success "montar o site"
    $dockerTried = $true
    docker compose --profile share up -d --wait
    Assert-Success "subir o Docker"
    & (Join-Path $bin "alembic.exe") upgrade head
    Assert-Success "atualizar o banco"

    & (Join-Path $bin "celery.exe") -A app.celery_app inspect ping --timeout 2 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw "Há um worker ligado. Feche-o antes." }

    # Valem só para os processos abaixo, no lugar do que está no .env.
    $env:FRONTEND_URL = $url
    $env:S3_PUBLIC_URL = $url
    $env:COOKIE_SECURE = "true"

    New-Item -ItemType Directory -Force $logs | Out-Null
    $processes += Start-Part "api" "fastapi.exe" @("run", "app/main.py", "--host", "127.0.0.1", "--port", "8000")
    $processes += Start-Part "musics" "celery.exe" @("-A", "app.celery_app", "worker", "-n", "musics@%h", "--loglevel=INFO")
    $processes += Start-Part "emails" "celery.exe" @("-A", "app.celery_app", "worker", "-Q", "emails", "-n", "emails@%h", "--loglevel=INFO")

    $deadline = (Get-Date).AddSeconds(60)
    while (-not (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)) {
        if ((Get-Date) -gt $deadline -or $processes[0].HasExited) {
            throw "A API não subiu. Veja a pasta logs."
        }
        Start-Sleep -Milliseconds 500
    }

    if ($LocalOnly) {
        Write-Host "`nStemly em $url (Ctrl+C para fechar)`n"
        while ($true) { Start-Sleep 1 }
    }
    else {
        if ($status.Self.CapMap.PSObject.Properties.Name -notcontains "funnel") {
            Write-Host "`nO Funnel ainda não está autorizado na sua conta do Tailscale."
            Write-Host "Abra o link que aparecer abaixo, autorize e volte para cá."
        }
        Write-Host "`nO site só abre depois da mensagem 'Available on the internet'."
        Write-Host "O endereço será $url (Ctrl+C para fechar)`n"
        # Sem --bg, o endereço público fecha junto com este comando.
        $funnelTried = $true
        tailscale funnel 8080
        Assert-Success "abrir o Funnel"
    }
}
finally {
    # Outro Ctrl+C aqui interromperia a limpeza e deixaria processos ligados.
    [void]$console::SetConsoleCtrlHandler([IntPtr]::Zero, $true)
    # Garante que o endereço público não fique aberto.
    if ($funnelTried) { tailscale funnel --https=443 off }
    foreach ($process in $processes) {
        if (-not $process.HasExited) { taskkill /T /F /PID $process.Id | Out-Null }
    }
    if ($dockerTried) { docker compose --profile share stop nginx }
    [void]$console::SetConsoleCtrlHandler([IntPtr]::Zero, $false)
    Pop-Location
}
