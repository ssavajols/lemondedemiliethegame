# Partie jouee par le robot, hors ecran : captures dans Saved\Screenshots puis planche.
$p = '.'
Remove-Item "$p\Saved\Screenshots\WindowsEditor\*.png" -ErrorAction Ignore -Confirm:$false
$t = Get-Date
$e = Start-Process "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" -PassThru -ArgumentList "$p\EmilieJeu.uproject", 'Niveau1', '-game', '-robot', '-RenderOffscreen', '-windowed', '-ResX=1280', '-ResY=720', '-nosplash', '-unattended', '-nosound', '-log', '-abslog=.\Outils\sonde\partie.log'
if (-not $e.WaitForExit(170000)) { "trop long : arret"; $e.Kill() }
"duree $([int]((Get-Date) - $t).TotalSeconds) s, captures : $((Get-ChildItem "$p\Saved\Screenshots\WindowsEditor\*.png" -ErrorAction Ignore).Count)"
Select-String -Path "$p\Outils\sonde\partie.log" -Pattern 'Error:|Accessed None|Fatal' | Select-Object -First 12 | ForEach-Object { $_.Line }
$env:PYTHONIOENCODING = 'utf-8'
& "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe" "$p\Outils\planche.py"