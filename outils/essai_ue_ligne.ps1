# Le jeu Unreal (lance par l'editeur, donc bavard) en hote ou en invite. Usage : essai_ue_ligne.ps1 HOTE|<code> [secondes] [-Robot]
param([string]$Role='HOTE',[int]$Sec=30,[switch]$Robot,[string]$Fin='LIGNE @erreur')
$l=".\Outils\sonde\ligne_ue_$Role.log"; Remove-Item $l -ErrorAction Ignore -Confirm:$false; $q=@('.\EmilieJeu.uproject','/Game/Emilie/Jeu','-game',"-ligne=$Role",'-windowed','-ResX=960','-ResY=540','-nosound','-unattended',"-abslog=$l"); if($Robot){ $q+='-robot' }
$p=Start-Process "$env:USERPROFILE\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $q -PassThru
for($i=0;$i -lt $Sec -and -not $p.HasExited;$i++){ Start-Sleep 1; if(Select-String $l -Pattern $Fin -Quiet -ErrorAction Ignore){ break } }
Stop-Process -Id $p.Id -Force -Confirm:$false -ErrorAction Ignore
Select-String $l -Pattern 'LIGNE|ROBOT|Accessed None' | Where-Object { $_.Line -notmatch 'commandline|Command Line' } | Select-Object -Last 25 | ForEach-Object { $_.Line.Substring(0,[Math]::Min(300,$_.Line.Length)) }
exit 0
