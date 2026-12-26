# Le Monde d'Émilie

**[Jouer à la version Unreal](https://sylvainlabs.github.io/lemondedemiliethegame/unreal/)** : https://sylvainlabs.github.io/lemondedemiliethegame/unreal/

C'est la version principale. Joue sur PC, avec Chrome de préférence. Le premier lancement télécharge environ 330 Mo.

**[Jouer à la version légère](https://sylvainlabs.github.io/lemondedemiliethegame/)** : https://sylvainlabs.github.io/lemondedemiliethegame/

Prends celle-ci sur téléphone, ou si l'autre ne démarre pas.

Un jeu de plateforme en 2D, gratuit, à jouer dans le navigateur. Il est tiré des histoires de la chaîne YouTube [Le Monde d'Émilie](https://www.youtube.com/@lemondedemilie).

Émilie traverse cinq niveaux et vingt cartes. On peut jouer seul, à deux sur le même écran, ou à deux en ligne.

## Commandes

| Action | Clavier | Manette |
| --- | --- | --- |
| Bouger | Flèches | Croix ou stick |
| Sauter | Espace | A |
| Lancer une étoile | X | X |
| Viser | Haut, ou Haut + un côté | Haut |
| Viser sans bouger | R ou L | L1, R1 ou L2 |
| Pause | Échap | Start |

À deux sur le même clavier, le joueur 1 prend ZQSD, Espace et F. Le joueur 2 prend les flèches, Maj droite et Entrée. Sur téléphone, les boutons sont à l'écran.

## Jouer en ligne

1. L'un des deux crée la partie. Un code de 5 lettres s'affiche.
2. L'autre tape ce code, et c'est parti.

Tu peux ajouter un mot de passe si tu veux.

Les deux navigateurs se parlent ensuite directement. Un service public, PeerJS, sert seulement à les mettre en relation au départ.

## Installer sur téléphone

Ouvre la version légère sur ton téléphone et touche « Installer le jeu ». Sur iPhone, passe par Safari, Partager, puis « Sur l'écran d'accueil ». Lance ensuite le jeu avec son icône : il se télécharge en entier (environ 100 Mo), et tu peux jouer sans connexion.

## Les épisodes sur YouTube

Chaque niveau reprend une histoire du soir de la chaîne [Le Monde d'Émilie](https://www.youtube.com/@lemondedemilie).

| Niveau | Épisode |
| --- | --- |
| 1. Le magasin de jouets | [La nuit au magasin de jouets](https://www.youtube.com/watch?v=ks7gKvB-yV8) |
| 2. Le port de Tonnerre | [Tonnerre, le dinosaure de la Baie Bleue](https://www.youtube.com/watch?v=Dem7V4wfdQg) |
| 3. Le monde à l'envers | [Émilie et le Monde à l'Envers](https://www.youtube.com/watch?v=LaKP3n2y8X4) |
| 4. Retour vers le futur | [Retour vers le futur](https://www.youtube.com/watch?v=SxEbEiqkLcU) |
| 5. Le Grincheux | [Le Grincheux](https://www.youtube.com/watch?v=uM6eoaUKN9c) |

## Ce qu'il y a dans le dépôt

- `docs/` : la version légère, publiée telle quelle par GitHub Pages.
- `docs/unreal/` : l'export web d'Unreal Engine.
- `outils/` : les tracés des niveaux, la fabrication des cartes, les tests et la logique de la version PC.
- `unreal/` : la configuration du projet Unreal Engine 5.9, et le module qui sert au jeu en ligne dans l'export web.
