# O que faz: roda a extração do BCB no Windows e mostra o que mudou na landing.
# Uso (na raiz do repositório): .\scripts\extrair.ps1  ou  .\scripts\extrair.ps1 -DataInicio 2025-01-01
param([string]$DataInicio = "", [string]$DataFim = "", [string]$Modo = "incremental")
$env:PYTHONPATH = "src"                                  # o pacote ft03 está em src/
$argsPy = @("-m", "ft03.extrair", "--modo", $Modo)        # comando base
if ($DataInicio) { $argsPy += @("--data-inicio", $DataInicio) }  # início opcional
if ($DataFim)    { $argsPy += @("--data-fim", $DataFim) }        # fim opcional (padrão: ontem)
& .\.venv\Scripts\python.exe @argsPy                      # usa o Python do ambiente virtual
if ($LASTEXITCODE -ne 0) { Write-Host "A extração falhou. Veja o manifesto em dados\landing\_manifestos."; exit 1 }
git status --short dados/landing | Select-Object -Last 5  # amostra do que vai para o Git
