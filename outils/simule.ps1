param([int]$Parties = 6, [int]$Dif = 0, [string]$Cartes = '')
Set-Location .\Outils
$a = if ($Cartes) { $Cartes.Split(' ') } else { 'boutique,nuit,sommet','port,ville,envers','rue,ecole,village','planche,bal,eclair,flocon','luge,caverne,queue,ciel,mer','phare,horloge' }; $k = 0
$p = $a | ForEach-Object { $k++; Start-Process node -ArgumentList 'simule.js', $_, $Parties, $Dif -NoNewWindow -PassThru -RedirectStandardOutput "sonde\s_${PID}_$k.txt" -RedirectStandardError "sonde\s_${PID}_$k.err" }
$p | Wait-Process -Timeout 100 -ErrorAction SilentlyContinue; $p | Where-Object { -not $_.HasExited } | Stop-Process; 1..$k | ForEach-Object { Get-Content "sonde\s_${PID}_$_.txt", "sonde\s_${PID}_$_.err" }
