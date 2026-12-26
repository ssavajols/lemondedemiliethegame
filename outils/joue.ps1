# Joue des cartes au robot, quatre a la fois. Usage : joue.ps1 "envers,rue" [secondes] [options]
param([string]$Cartes, [int]$Secondes = 55, [string]$Plus = '')
$env:RACINE = './Web'; Set-Location .\Outils; $l = $Cartes.Split(','); $port = 8200
for ($i = 0; $i -lt $l.Count; $i += 5) {
  $l[$i..([Math]::Min($i + 4, $l.Count - 1))] | ForEach-Object { $port++; Start-Process node -ArgumentList 'essai_web.js', "`"robot=1&carte=$_$Plus`"", $Secondes, $_, $port -NoNewWindow -PassThru -RedirectStandardOutput "sonde\r_$_.txt" } | Wait-Process
}
$l | ForEach-Object { Get-Content "sonde\r_$_.txt" -Encoding utf8 | Select-Object -First 5 }
