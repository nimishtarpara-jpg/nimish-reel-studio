$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Python = Join-Path $Root '.venv\Scripts\python.exe'
$HfCli = Join-Path $Root '.venv\Scripts\hf.exe'
$ModelDir = Join-Path $Root 'models\mithi-v1-flash'
$EnvFile = Join-Path $Root '.env'

if (-not (Test-Path $Python)) {
    throw "Project virtual environment not found. First follow the Quick start in README.md."
}

Write-Host 'Installing Hugging Face Hub CLI...' -ForegroundColor Cyan
& $Python -m pip install --upgrade huggingface_hub
if ($LASTEXITCODE -ne 0) { throw 'Could not install huggingface_hub.' }

New-Item -ItemType Directory -Force -Path (Split-Path $ModelDir) | Out-Null
if (-not (Test-Path (Join-Path $ModelDir 'config.json'))) {
    Write-Host 'Downloading Oomni/mithi-v1-flash model files...' -ForegroundColor Cyan
    & $HfCli download Oomni/mithi-v1-flash --local-dir $ModelDir
    if ($LASTEXITCODE -ne 0) { throw 'Hugging Face model download failed.' }
} else {
    Write-Host 'Mithi model folder already exists; skipping download.' -ForegroundColor Green
}

Write-Host 'Installing the model repository dependencies...' -ForegroundColor Cyan
& $Python -m pip install -r (Join-Path $ModelDir 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Mithi dependency installation failed.' }
& $Python -m spacy download en_core_web_sm
if ($LASTEXITCODE -ne 0) { throw 'Could not install the spaCy English model required by upstream Mithi setup.' }

if (-not (Test-Path $EnvFile)) {
    Copy-Item (Join-Path $Root '.env.example') $EnvFile
}
$Existing = Get-Content $EnvFile -Raw
$Settings = @{
    'MITHI_MODEL_DIF' = 'models/mithi-v1-flash'
    'MITHI_DEVICE' = 'cpu'
    'MITHI_THREADS' = '2'
}
foreach ($Key in $Settings.Keys) {
    if ($Existing -match "(?m)^$Key=") {
        $Existing = [regex]::Replace($Existing, "(?m)^$Key=.*$", "$Key=$($Settings[$Key])")
    } else {
        $Existing += "`r`n$Key=$($Settings[$Key])"
    }
}
Set-Content -Path $EnvFile -Value $Existing -Encoding UTF8

Write-Host 'Mithi installation completed. Run a voice test:' -ForegroundColor Green
Write-Host 'python -m reel_studio.cli synthesize --lang hi --voice charvi --text "नमस्ते, यह एक आवाज़ परीक्षण है।" --out output\mithi-hi.wav'
Write-Host 'For Gujarati, change --lang hi to --lang gu and use Gujarati-script text.'
