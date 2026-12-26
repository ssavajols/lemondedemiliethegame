# Construit le jeu complet dans Unreal. Etape : tout, images ou code
param([string]$Etape = 'tout')
$p = '.'; $env:EMILIE_ETAPE = $Etape; $t = Get-Date
& "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$p\EmilieJeu.uproject" -run=pythonscript "-script=$p\Outils\construit_jeu.py" -unattended -nosplash -nullrhi -stdout -FullStdOutLogOutput |
    Select-String 'LogPython: Error|LogBlueprint: Error|Fatal' | Select-Object -First 12
"code $LASTEXITCODE, $([int]((Get-Date) - $t).TotalSeconds) s"
Get-Content "$p\Outils\sonde\construit_jeu.txt" -Encoding UTF8
