param([string]$OutputDirectory=$PSScriptRoot,[switch]$Extract)
$ErrorActionPreference='Stop'
$name='PortSim-v1.2.1-Windows-x64.zip'
$expectedHash='3333C2CEA2B1F2921C16793D8DCE5F3E1DC9CF4235EA255CB0A45C0F34BED226'
$parts=1..5 | ForEach-Object { Join-Path $PSScriptRoot ($name+'.'+$_.ToString('000')) }
foreach($part in $parts) { if(-not (Test-Path -LiteralPath $part)) {throw "Missing archive part: $part"} }
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$output=Join-Path $OutputDirectory $name
if(-not (Test-Path -LiteralPath $output)) {
    $destination=[IO.File]::Open($output,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try {
        foreach($part in $parts) {
            $source=[IO.File]::OpenRead($part)
            try {$source.CopyTo($destination)} finally {$source.Dispose()}
        }
    } finally {$destination.Dispose()}
}
if((Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash -ne $expectedHash) {
    throw "Archive checksum mismatch. Keep the five original parts together and remove any incomplete restored ZIP before retrying: $output"
}
Write-Host "Verified original package ZIP: $output"
if($Extract) {
    $folder=Join-Path $OutputDirectory 'PortSim-v1.2.1-Windows-x64'
    if(Test-Path -LiteralPath $folder) {Write-Host "Package folder already exists; preserving it: $folder"}
    else {Expand-Archive -LiteralPath $output -DestinationPath $OutputDirectory}
    Write-Host "Run: $folder\StartPortSim.cmd"
}
