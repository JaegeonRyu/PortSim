param(
    [string]$Engine='C:\Program Files\Epic Games\UE_5.6',
    [string]$OutputDirectory=(Join-Path ([Environment]::GetFolderPath('Desktop')) 'PortSim-v1.2.1-Windows-x64'),
    [Parameter(Mandatory)][string]$NodeRuntimeDirectory
)
$ErrorActionPreference='Stop'
$version='1.2.1'
$projectRoot=Split-Path $PSScriptRoot -Parent
$repository=Split-Path $projectRoot -Parent
$project=Join-Path $projectRoot 'PortSim.uproject'
$releaseRoot=Join-Path $projectRoot "Saved\Releases\v$version"
$archive=Join-Path $releaseRoot 'Archive'
if(Test-Path -LiteralPath $OutputDirectory) { throw "Output already exists: $OutputDirectory" }
if(-not (Test-Path -LiteralPath (Join-Path $NodeRuntimeDirectory 'node.exe'))) { throw 'Node runtime is missing' }
New-Item -ItemType Directory -Path $releaseRoot -Force | Out-Null
& (Join-Path $PSScriptRoot 'BuildPortSim.ps1') -Engine $Engine
$previousCache=${env:UE-LocalDataCachePath}
try {
    ${env:UE-LocalDataCachePath}=Join-Path $projectRoot 'Saved\ReleaseDDC'
    & (Join-Path $Engine 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$project" -noP4 -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -iostore -archive "-archivedirectory=$archive" -prereqs -nodebuginfo -unattended -utf8output -NoXGE '-UbtArgs=-NoUBA' '-AdditionalCookerOptions=-DDC=InstalledNoZenLocalFallback'
    if($LASTEXITCODE -ne 0) { throw "BuildCookRun failed with code $LASTEXITCODE" }
} finally { ${env:UE-LocalDataCachePath}=$previousCache }
$windows=Join-Path $archive 'Windows'
if(-not (Test-Path -LiteralPath (Join-Path $windows 'PortSim.exe'))) { throw 'Packaged executable is missing' }
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
Get-ChildItem -LiteralPath $windows -Force | Copy-Item -Destination $OutputDirectory -Recurse -Force
foreach($folder in @('Dashboard','Document','VesselData')) {
    Copy-Item -LiteralPath (Join-Path $repository $folder) -Destination (Join-Path $OutputDirectory $folder) -Recurse -Force
}
$scripts=Join-Path $OutputDirectory 'PortSim\Scripts'
New-Item -ItemType Directory -Path $scripts -Force | Out-Null
foreach($script in @('LaunchDashboard.ps1','LaunchRelease.ps1')) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot $script) -Destination $scripts }
$runtime=Join-Path $OutputDirectory 'Runtime'
New-Item -ItemType Directory -Path $runtime -Force | Out-Null
Get-ChildItem -LiteralPath $NodeRuntimeDirectory -File | Copy-Item -Destination $runtime
$startSimulation=@'
@echo off
setlocal
set "PSModulePath="
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0PortSim\Scripts\LaunchRelease.ps1" %*
if errorlevel 1 pause
'@
$startDashboard=@'
@echo off
setlocal
set "PSModulePath="
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0PortSim\Scripts\LaunchDashboard.ps1" -Background -NodePath "%~dp0Runtime\node.exe" %*
if errorlevel 1 pause
'@
[IO.File]::WriteAllText((Join-Path $OutputDirectory 'StartPortSim.cmd'),$startSimulation.Replace("`n","`r`n")+"`r`n",[Text.Encoding]::ASCII)
[IO.File]::WriteAllText((Join-Path $OutputDirectory 'StartDashboard.cmd'),$startDashboard.Replace("`n","`r`n")+"`r`n",[Text.Encoding]::ASCII)
$commit=(& git -C $repository rev-parse HEAD).Trim()
$branch=(& git -C $repository branch --show-current).Trim()
$nodeVersion=(& (Join-Path $runtime 'node.exe') --version).Trim()
$metadata=[ordered]@{version=$version;platform='Windows x64';configuration='Shipping';engine='5.6';commit=$commit;branch=$branch;node=$nodeVersion;built_at_utc=[DateTime]::UtcNow.ToString('o');release_changes=@('ProjectVersion=1.2.1','Dashboard package version=1.2.1','Release launchers and packaging script');excluded='Uncommitted Ryu AGV scheduling work'}
$metadata | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $OutputDirectory 'VERSION.json') -Encoding UTF8
$readme=@'
PortSim v1.2.1 - Windows x64 Shipping

StartPortSim.cmd: 시뮬레이션과 웹 대시보드를 함께 실행합니다.
StartDashboard.cmd: 대시보드만 실행합니다.
대시보드 기본 주소: http://127.0.0.1:4173
다른 PortSim 서버가 실행 중이면 4174~4192 중 사용 가능한 주소를 자동 선택합니다.

폴더 전체를 유지하세요. PortSim 내부의 Binaries/Config/Content/Scripts 폴더를 밖으로 옮기면 실행되지 않습니다.
Unreal Editor 및 별도 Node.js 설치는 필요하지 않습니다.
Windows 10/11 x64와 DirectX 12 지원 그래픽 카드가 필요합니다.
VC++ 런타임이 없으면 Engine/Extras/Redist/en-us/vc_redist.x64.exe를 설치하세요.
설정, 결과 및 실시간 대시보드 데이터는 PortSim/Saved에 저장됩니다.
서버는 백그라운드에 남아 다음 실행에서 재사용됩니다.
사용 문서와 선박 CSV 예시는 Document 및 VesselData 폴더를 참고하세요.

팀 저장소 main 기반 packaging-windows 브랜치 배포입니다.
STS 경로 우회, AGV 통제 해제 후 운행 재개 및 STS 본체 거리 센서 수정을 포함합니다.
STS는 외형 폭 기준 최소 28m 간격과 접근 속도에 따른 감속을 적용합니다.
Ryu의 미커밋 AGV 배차 개선 작업은 포함하지 않았습니다.
정확한 기준 커밋 및 런타임 버전은 VERSION.json을 참고하세요.
'@
$readme | Set-Content -LiteralPath (Join-Path $OutputDirectory 'README.txt') -Encoding UTF8
$game=Join-Path $OutputDirectory 'PortSim\Binaries\Win64\PortSim-Win64-Shipping.exe'
$hashes=@($game,(Join-Path $runtime 'node.exe')) | ForEach-Object { Get-FileHash -LiteralPath $_ -Algorithm SHA256 | Select-Object Hash,Path }
$hashes | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $OutputDirectory 'SHA256.json') -Encoding UTF8
Write-Output "RELEASE_READY: $OutputDirectory"
