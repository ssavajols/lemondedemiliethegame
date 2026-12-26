# L'exe final : invite chez un hote web, ou hote d'un invite web. Usage : essai_exe_ligne.ps1 INVITE|HOTE
param([string]$Sens='INVITE',[int]$Port=9750)
$n=(Get-ChildItem C:\Emscripten\emsdk\node -Recurse -Filter node.exe | Select-Object -First 1).FullName; $o='.\Outils\sonde'; $c="$o\code_exe.txt"; $exe='.\Jeu_PC\Windows\LeMondeDEmilie.exe'
Remove-Item $c -ErrorAction Ignore -Confirm:$false
$h=Start-Process $n -ArgumentList '.\Outils\hote_web.js','http://localhost:8095','port','35',$Port,$c -PassThru -WindowStyle Hidden -RedirectStandardOutput "$o\hote_exe.log"
for($i=0;$i -lt 60 -and -not (Test-Path $c);$i++){ Start-Sleep -Milliseconds 300 }
$g=Start-Process $exe -ArgumentList "-ligne=$(Get-Content $c)",'-robot','-windowed','-ResX=1280','-ResY=720','-nosound' -PassThru
$h.WaitForExit(50000) | Out-Null
# seulement le jeu lance ici : le lanceur et son enfant
Get-CimInstance Win32_Process -Filter "ParentProcessId=$($g.Id)" | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction Ignore }; Stop-Process -Id $g.Id -Force -Confirm:$false -ErrorAction Ignore
Get-Content "$o\hote_exe.log" -Encoding UTF8
exit 0
