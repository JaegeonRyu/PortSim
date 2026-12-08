param([switch]$NoBrowser)
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
& (Join-Path $PSScriptRoot 'LaunchDashboard.ps1') -Background -NoBrowser:$NoBrowser -NodePath (Join-Path $root 'Runtime\node.exe')
$userDir=(Join-Path $root 'PortSim').Replace('\','/')+'/'
Start-Process -FilePath (Join-Path $root 'PortSim.exe') -WorkingDirectory $root -ArgumentList @('-windowed','-ResX=1600','-ResY=900',"`"-UserDir=$userDir`"")
