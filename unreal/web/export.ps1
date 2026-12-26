# Essai d'export web (Wasm) dans .\Essai_web\Sortie
$env:EMSDK='C:\Emscripten\emsdk'; $env:WASM_EMSDK_ROOT='C:\Emscripten\emsdk'
$env:EMSDK_NODE=(Get-ChildItem C:\Emscripten\emsdk\node -Recurse -Filter node.exe | Select-Object -First 1).FullName; $env:EMSDK_PYTHON=(Get-ChildItem C:\Emscripten\emsdk\python\*\python.exe | Select-Object -First 1).FullName
$d=Get-Date
& "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun '-project=.\Essai_web\LeMondeDEmilie.uproject' -noP4 -platform=Wasm -clientconfig=Shipping -installed -build -cook -stage -pak -iostore -package -archive '-archivedirectory=.\Essai_web\Sortie' '-map=/Game/Emilie/Jeu' -unattended -utf8output *> .\Essai_web\export.log
"code $LASTEXITCODE, $([int]((Get-Date)-$d).TotalSeconds) s"
Select-String .\Essai_web\export.log -Pattern 'error:|error C|Error:|Exception:|BUILD |ERROR:' | Select-Object -First 15 | ForEach-Object { $_.Line.Substring(0,[Math]::Min(300,$_.Line.Length)) }
Get-ChildItem .\Essai_web\Sortie -Recurse -File -ErrorAction Ignore | Where-Object FullName -notmatch 'Wasm-Debug' | Sort-Object Length -Descending | Select-Object -First 25 | ForEach-Object { "{0,9:N1} Mo  {1}" -f ($_.Length/1MB), $_.FullName }