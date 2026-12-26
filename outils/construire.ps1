# Reconstruit le contenu genere du jeu (Content\Jeu et Niveau1) puis affiche le journal.
$p = '.'
foreach ($d in 'Jeu', 'Essai', 'Essai3', 'Niveau1.umap') {
    if (Test-Path "$p\Content\$d") { Remove-Item "$p\Content\$d" -Recurse -Force -Confirm:$false }
}
$t = Get-Date
& "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$p\EmilieJeu.uproject" -run=pythonscript "-script=$p\Outils\construit.py" -unattended -nosplash -nullrhi -stdout -FullStdOutLogOutput |
    Select-String 'LogPython: Error|LogBlueprint: Error|Fatal' | Select-Object -First 12
"code $LASTEXITCODE, $([int]((Get-Date) - $t).TotalSeconds) s"
Get-Content "$p\Outils\sonde\construit.txt" -Encoding UTF8
