param([string]$Engine='C:\Program Files\Epic Games\UE_5.6')
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$runPath=Join-Path $projectRoot ('Saved/Tests/ModelAssets/'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$cachePath=(Join-Path $runPath 'DDC').Replace('\','/')
$editor=Join-Path $Engine 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
foreach($phase in @('cold','warm')) {
    $log=Join-Path $runPath ($phase+'.log')
    & $editor (Join-Path $projectRoot 'PortSim.uproject') -unattended -nosound -nullrhi `
        -run=pythonscript "-script=$PSScriptRoot/validate_model_assets.py" `
        '-DDC=PortSimAssetTestDDC' "-ini:Engine:[PortSimAssetTestDDC]:Root=(Type=FileSystem,Path=$cachePath)" `
        "-abslog=$log" *> (Join-Path $runPath ($phase+'_console.log'))
    $exitCode=$LASTEXITCODE
    $text=Get-Content -LiteralPath $log -Raw
    if($exitCode -ne 0 -or $text -notmatch 'PORTSIM_ASSET_CHECK_PASS 13' -or
        $text -match 'LogStaticMesh: Error:|Ensure condition failed|Fatal error|LogPython: Error:') {
        throw "Model asset $phase validation failed: $log"
    }
    Write-Output "PASS model assets $phase : $log"
}
