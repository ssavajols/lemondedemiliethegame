# Partie jouee par le robot, hors ecran. -Carte : carte de depart (0 a 8), -Secondes : duree maximale
param([int]$Carte = 0, [int]$Secondes = 60, [string]$Plus = "")
$p = '.'; $j = "$p\Outils\sonde\partie_$Carte.log"
$a = "$p\EmilieJeu.uproject", '/Game/Emilie/Jeu', '-game', '-robot', "-carte=$Carte", '-RenderOffscreen', '-windowed', '-ResX=1280', '-ResY=720', '-nosplash', '-unattended', '-nosound', '-log', "-abslog=$j", "-userdir=$p\Outils\sonde\essai_$Carte"
Remove-Item "$p\Outils\sonde\essai_$Carte\Saved\Screenshots" -Recurse -Force -Confirm:$false -ErrorAction Ignore
if ($Plus) { $a += $Plus.Split(" ") }
$e = Start-Process "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" -PassThru -ArgumentList $a
if (-not $e.WaitForExit(($Secondes + 25) * 1000)) { $e.Kill(); "arret apres $Secondes s" }
Select-String -Path $j -Pattern '\] ROBOT', 'Error:', 'Accessed None', 'Infinite loop', 'Fatal' | Select-Object -First 60 | ForEach-Object { $_.Line -replace '^\[[^\]]*\]\[[^\]]*\]', '' }
Get-ChildItem "$p\Outils\sonde\essai_$Carte" -Recurse -Filter *.png -ErrorAction Ignore | Measure-Object | ForEach-Object { "captures : $($_.Count)" }
