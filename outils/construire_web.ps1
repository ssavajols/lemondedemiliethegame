# Variante navigateur du jeu Unreal : meme contenu, le panneau en ligne passe par la page (PontWeb). Reconstruire ensuite la version PC : prepare_ue.py code puis construire_jeu.ps1 code
$env:EMILIE_WEB = '1'; $env:EMILIE_ETAPE = 'code'; $env:PYTHONIOENCODING = 'utf-8'
try {
    & "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe" -X utf8 .\Outils\prepare_ue.py code | Out-Null
    & "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" .\Essai_web\LeMondeDEmilie.uproject "-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,ToolsetRegistry,BlueprintToolsets,EditorToolset" -run=pythonscript "-script=.\Outils\construit_jeu.py" -unattended -nosplash -nullrhi -stdout -FullStdOutLogOutput |
        Select-String 'LogPython: Error|LogBlueprint: Error|Fatal' | Select-Object -First 12
} finally { $env:EMILIE_WEB = $null; $env:EMILIE_ETAPE = $null }
Get-Content .\Outils\sonde\construit_jeu.txt -Encoding UTF8
