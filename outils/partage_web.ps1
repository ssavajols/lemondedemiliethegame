# Version navigateur a partager : dossier + zip (index.html a la racine, compatible avec un hebergeur de jeux HTML5)
$web = '.\Web'; $d = '.\Partage\LeMondeDEmilie_navigateur'; $zip = "$d.zip"
New-Item -ItemType Directory -Force $d | Out-Null
robocopy $web $d /MIR /XF jeu.json /NJH /NJS /NDL /NFL /NP | Out-Null
Get-ChildItem "$d\donnees\decors\*.png" | Remove-Item -Confirm:$false   # anciens decors, que le jeu ne charge plus
$lire = @"
LE MONDE D'EMILIE - prototype

Pour jouer : decompresse tout le dossier, puis double-clique sur index.html (Chrome, Edge ou Firefox).

Clavier : fleches pour bouger, Espace pour sauter, X pour lancer des etoiles, Haut + X pour viser en l'air, Haut + une direction + X pour tirer en diagonale, R ou L pour viser sans bouger, Echap pour la pause, M pour couper le son.
Manette : croix ou stick pour bouger, A pour sauter, X pour lancer.
A deux : choisis 2 joueurs a l'accueil. Joueur 1 : manette 1, ou ZQSD, Espace et F. Joueur 2 : manette 2, ou fleches, Maj droite et Entree.
Telephone : boutons a l'ecran, telephone a l'horizontale.
En ligne a deux : ouvrez le jeu chacun chez soi et choisissez Jouer en ligne. L'un cree la partie et donne le code de 5 lettres ; l'autre tape ce code. Un mot de passe est possible en plus. Celui qui cree est l'hote : il doit garder le jeu ouvert a l'ecran.
"@
[IO.File]::WriteAllText("$d\LISEZ-MOI.txt", $lire, (New-Object Text.UTF8Encoding $true))
& "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe" .\Outils\pwa.py $d
if (Test-Path $zip) { Remove-Item $zip -Confirm:$false }
& "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe" -c "import shutil; shutil.make_archive(r'$d','zip',r'$d')"
"{0} fichiers, zip {1:N1} Mo" -f (Get-ChildItem $d -Recurse -File).Count, ((Get-Item $zip).Length/1MB)
