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
    if(Test-Path -LiteralPath $folder) {
        $marker=Join-Path $folder '.package-sha256'
        if(-not (Test-Path -LiteralPath $marker) -or (Get-Content -LiteralPath $marker -Raw).Trim() -ne $expectedHash) {
            throw "An existing package folder will not be overwritten. Use another output directory: $folder"
        }
        Write-Host "Verified package folder already exists: $folder"
    }
    else {
        # Windows PowerShell 5 Expand-Archive fails on the long reference-image
        # names in this package. Windows' built-in tar supports those ZIP paths.
        $tar=Join-Path $env:SystemRoot 'System32\tar.exe'
        if(-not (Test-Path -LiteralPath $tar)) {throw 'Windows tar.exe is required (Windows 10/11).'}
        $staging=Join-Path $OutputDirectory ('.portsim-extract-'+[Guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $staging | Out-Null
        & $tar -xf $output -C $staging
        if($LASTEXITCODE -ne 0) {throw "ZIP extraction failed. Diagnostic files remain at: $staging"}
        $stagedPackage=Join-Path $staging 'PortSim-v1.2.1-Windows-x64'
        foreach($required in @('PortSim.exe','Runtime\node.exe','PortSim\Binaries\Win64\PortSim-Win64-Shipping.exe','StartPortSim.cmd')) {
            if(-not (Test-Path -LiteralPath (Join-Path $stagedPackage $required))) {throw "Extracted package is missing $required"}
        }
        $root=[IO.Path]::GetFullPath($OutputDirectory).TrimEnd('\')+'\'
        if(-not [IO.Path]::GetFullPath($stagedPackage).StartsWith($root,[StringComparison]::OrdinalIgnoreCase) -or
            -not [IO.Path]::GetFullPath($folder).StartsWith($root,[StringComparison]::OrdinalIgnoreCase)) {throw 'Unexpected extraction destination'}
        [IO.File]::WriteAllText((Join-Path $stagedPackage '.package-sha256'),$expectedHash)
        [IO.Directory]::Move([IO.Path]::GetFullPath($stagedPackage),[IO.Path]::GetFullPath($folder))
        Remove-Item -LiteralPath $staging
    }
    Write-Host "Run: $folder\StartPortSim.cmd"
}
