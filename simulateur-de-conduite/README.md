# Conduire à Nantes

Double-cliquez sur `index.html` (Chrome, Edge, Safari ou Firefox). Aucune installation, aucune connexion nécessaire.

## La carte

Nantes et sa banlieue, d'Indre et Saint-Herblain à l'ouest jusqu'à Thouaré et Basse-Goulaine à l'est, d'Orvault et La Chapelle-sur-Erdre au nord jusqu'à Rezé, Vertou et Les Sorinières au sud (environ 21 × 18 km). Les trois lignes de tram sont entières, comme les lignes de bus qui restent dans cette zone (seules celles qui partent loin en campagne, vers Le Cellier ou Brains, s'arrêtent au bord). Les voies réservées aux bus et les courtes trémies sont maintenant dans la carte. Il n'y a plus de mur invisible : on peut sortir de la zone cartographiée et rouler dans la campagne, jusqu'à plus d'un kilomètre au-delà.

Pistes cyclables : les bandes et pistes cyclables d'OpenStreetMap (environ 4 300 rues) sont peintes en vert, avec une ligne blanche discontinue et un pictogramme vélo ; les voitures roulent à côté, jamais dessus. Des cyclistes y circulent (ou au bord droit des rues sans bande) : ils pédalent, s'arrêtent aux feux rouges et freinent devant un obstacle. Percutés en voiture, ils tombent avec leur vélo (passant tué) et peuvent être fouillés ; frappés, ils chutent puis repartent vite. Ils se trouvent dans `js/bikes.js`.

Vélos : F près d'un cycliste (même en marche) lui prend son vélo ; il tombe puis s'enfuit à pied. On peut aussi voler les vélos garés aux arceaux, sur des places de stationnement libres. Le vol compte comme un vol de véhicule (100 points, une étoile). On roule à 36 km/h, 50 en sprintant avec Maj, moins en montée ; il n'y a ni moteur ni compte-tours. À vélo, on renverse les passants sans les tuer, un choc à plus de 20 km/h fait tomber, et le sens interdit est permis dans les rues à 30 km/h ou moins. Le vélo laissé quelque part y reste (les quatre derniers véhicules quittés sont gardés). Réglages : `VELO` dans `js/rides.js`.

Les immeubles ressemblent davantage à ceux de Nantes : tuffeau et ardoise dans le centre et les vieux quartiers, encadrements de fenêtres en tuffeau et volets aux couleurs nantaises sur les maisons, balcons à garde-corps sur les immeubles, toits de tuiles surtout au sud de la Loire (Rezé, Trentemoult).

La ville est découpée en carrés de 420 m chargés autour du joueur et déchargés derrière lui (`stream()` dans `js/world.js`) : la mémoire reste raisonnable malgré la taille de la carte.

## Commandes

| Touche | Action |
|---|---|
| Z S Q D ou flèches | Accélérer, freiner, tourner (S à l’arrêt : marche arrière) |
| C, ou 1 2 3 4 | Vue poursuite, dessus, intérieur, capot |
| Espace | En tournant : déraper. Garder Z et la direction pour tenir la glisse, relâcher pour en sortir |
| A / E / X | Clignotant gauche, droit, détresse |
| B, souris | Regarder derrière, autour |
| F | Descendre, monter, voler une voiture, une moto, un vélo, un bus, un tram ou une voiture de police ; devant une porte : entrer, sortir |
| V, à pied | Faire signe à un bus ; monter en passager dans un bus ou un tram arrêté |
| À bord, en passager | F demander l'arrêt et descendre, Z S Q D marcher, Espace s'asseoir ou se lever |
| À pied : Z S Q D, Maj, Espace, E ou clic | Se déplacer, courir vite, sauter, frapper |
| R, à pied | Voler un passant, fouiller une victime à terre, voler dans un frigo (immeubles, maisons) ou vider la caisse d'un magasin |
| O, dans un restaurant, un café, un bar ou une boulangerie | Ouvrir la carte, 1 à 6 pour choisir le plat, puis 1 sur place ou 2 à emporter (O ou Échap pour fermer) |
| Dans l'eau | Z S Q D nager, Maj nager plus vite ; on sort en atteignant la rive |
| K | Afficher ou masquer les commandes à l'écran |
| À vélo : Z S Q D, Maj, Espace, H | Pédaler, freiner, tourner ; sprinter en danseuse ; bloquer la roue arrière ; sonnette |
| T | Remettre la voiture sur la route |
| H / M / Échap | Klaxon (sirène en voiture de police), son, pause |

Les manettes et volants reconnus par le navigateur fonctionnent aussi.

En balade (onglet Rouler), les infractions déclenchent un avis de recherche de 1 à 5 étoiles : feu ou stop grillé, excès de vitesse de plus de 15 km/h, sens interdit, conduite hors de la route, accident. La poursuite ne s'arrête pas tant qu'il reste un policier : éliminez-les tous à coups de poing, en les renversant ou en détruisant leur voiture. Plus il y a d'étoiles, plus ils sont nombreux (6 au maximum). À l'arrêt, un policier descend, ouvre votre portière et vous frappe ; à pied, il vous court après et vous frappe. Les passants et les policiers renversés à plus de 11 km/h meurent. Les chocs abîment surtout la voiture (tôle froissée, fumée, perte de puissance, puis panne à 0) et un peu le conducteur, dont la vie remonte avec le temps. La voiture peut tomber à l'eau depuis un quai, ou depuis un pont si on heurte le garde-corps assez vite : F pour sortir et nager, sinon on se noie. Vous repartez de l'hôpital. La police se désactive dans l'onglet Rouler.

Points (seulement avec la police active ; sans police ils ne s'affichent pas) : chaque infraction rapporte des points (excès de vitesse 40, feu ou stop grillé 50, sens interdit 40, hors de la route 30, accident 40, choc avec la police 60, agression 30, vol à l'arraché ou fouille 75, vol sur un policier 120, vol de véhicule 100, coup sur un policier 60, passant tué 150, vol dans un frigo 50, caisse d'un magasin 120). Chaque mort compte une fois et une seule, qu'il soit tué en voiture ou à coups de poing; s'y ajoutent 10 points par seconde de poursuite (le double si un policier est à moins de 30 m), 250 par policier éliminé et 300 quand ils le sont tous. Chaque infraction compte tout de suite, sans délai : deux feux grillés à la suite rapportent deux fois ; un excès de vitesse, un sens interdit ou une conduite hors de la route comptent dès qu'ils commencent, puis toutes les 3 s tant qu'ils durent. Aucun multiplicateur ; l'avis de recherche s'affiche sans étoiles. Le barème, le record, les points et l'argent sont dans le menu (onglet Rouler). Le bouton Menu, en haut à droite, ramène au menu à tout moment. Les points restent acquis quand la poursuite s'arrête ; une nouvelle partie repart à 0 point et 50 € (le record est gardé) ; on ne perd ses points et son argent qu'à la mort (passage à l'hôpital). Le total s'affiche à côté de l'argent ; le meilleur score est gardé.

À pied, Z S Q D font avancer et tourner ; la souris oriente la vue après un clic (Échap la libère et met en pause). En vue poursuite sans souris, Q et D font pivoter le personnage et la caméra, Z avance et S recule : on voit toujours là où il regarde. Espace près d'une voiture arrêtée fait monter sur son toit ; un 2e appui saute de l'autre côté. Espace devant une barrière, une rambarde ou le rebord d'un bassin la fait enjamber (et plonger si c'est de l'eau). Escalade à la manière de Fortnite, 4 m au plus : face à un rebord à portée de main, Espace et le personnage se hisse tout seul ; face à un mur plus haut, Espace le fait courir sur le mur, et un 2e appui quand le curseur est dans la zone verte relance l'élan (une seule fois). Appuyer en rafale fait lâcher le mur. La limite de 4 m (4,4 m exactement) se mesure depuis le sol au pied du mur, jamais en altitude : un mur de 4 m se grimpe partout, en haut comme en bas de la ville, en marchant avec la relance au bon moment ; en arrivant en courant (Maj), c'est plus facile. Face à un mur trop haut, un message donne sa hauteur. Dès que les mains atteignent le rebord, il se hisse automatiquement et marche sur le toit. Les chutes de haut se voient (bras qui battent, caméra qui suit) ; au-delà de 2 m on roule au sol, au-delà de 4 m on se blesse.

Manger : O ouvre la carte, dans un restaurant, un bar, un fast-food ou une boulangerie, ou devant sa porte. On commande avec les chiffres ou en cliquant. Après le choix du plat, on choisit 1 Sur place ou 2 À emporter. Sur place, le personnage entre (si on commande devant la porte), marche jusqu'à une chaise libre et s'assoit ; l'assiette est posée sur la table avec couverts et verre, il mange à la fourchette et le plat diminue bouchée par bouchée. À emporter, le plat est emballé (sandwich en papier, gobelet à couvercle, boîte à pizza, cornet…) et on mange en marchant. Les plats ressemblent à ce qu'ils sont (galette, pizza, burger, sushis, ramen, pâtes, salade, viennoiseries, glace, bière, vin, cidre, café…). Ensuite on gagne de la vie.

Frapper (E) vise la personne la plus proche, même si on regarde ailleurs. Voler (R) se voit : le personnage se fend vers le passant, plonge la main dans sa poche et ramène le portefeuille contre lui ; le passant est figé le temps du geste, puis s'enfuit ou riposte (un passant sur cinq se défend). Fouiller une victime à terre prend environ trois secondes : on s'agenouille à côté du torse, on tâte la veste, on fouille la poche, on sort le portefeuille et on l'ouvre.

En marche arrière, S recule et Z freine. La boîte de vitesses est automatique (plus de boîte manuelle). Les motos reculent au pas. Les voitures très puissantes accélèrent un peu moins fort à haute vitesse (Ferrari : 0 à 100 en 2,7 s, 0 à 200 en 7,2 s). Les sauts de voiture et de moto montent un peu plus haut.

Argent : on démarre avec 50 €, affichés au-dessus de la barre de vie. On en gagne en volant les passants (R) ou en fouillant les victimes et les policiers à terre ; on le dépense au restaurant. La carte dépend du lieu : type de cuisine OpenStreetMap (801 restaurants, cafés et bars de Nantes), sinon le nom (crêperie, pizzeria, sushis…), sinon la nature du lieu. Chaque repas redonne de la vie. Dans les maisons et les appartements, R près du frigo vole une boisson ou de quoi manger (50 points) ; dans les magasins, R au comptoir vide la caisse (40 à 220 €, jusqu'à 500 € dans une bijouterie, une pharmacie, une cave ou un magasin d'électronique ; 120 points). Chaque frigo ou caisse ne se vole qu'une fois. Une personne sur cinq se défend quand on la frappe ou qu'on la vole : elle vous poursuit et vous frappe, et un gros coup peut vous faire tomber. Les morts ne se relèvent pas, y compris dans les bâtiments.

À grande vitesse, une voiture qui passe le haut d'une côte peut décoller, plus ou moins selon la vitesse et la cassure de la pente ; l'atterrissage brutal abîme la voiture. Les sauts restent modestes ; en vol, une ombre reste au sol sous la voiture, la caméra la laisse monter un peu et de la poussière jaillit à l'atterrissage. À pied, on tombe à l'eau en marchant au-delà d'un quai ou d'un pont, et on tombe en heurtant un mur en plein sprint. Dans l'eau, on nage vraiment jusqu'à la rive, que ce soit après une chute ou après être sorti d'une voiture qui coule.

Vie des véhicules : 300 pour les voitures, 500 pour la Lamborghini, 120 à 150 pour les motos, 60 pour les vélos, 800 pour les bus, 1000 pour le tram. À moto, un choc violent vous fait tomber. Le tram reste sur ses rails.

On peut entrer dans tous les bâtiments qui ont une porte sur la rue : commerces, bars, restaurants, églises, musées, immeubles, maisons. Les commerces portent leur vrai nom et sont à leur vraie place ; leurs vitrines et leurs intérieurs sont inventés d'après le type de commerce, et varient d'un lieu à l'autre : taille de la pièce, couleur des murs, sol (parquet, tomettes, damier, carrelage, moquette), bois des meubles, disposition parfois en miroir, plantes, cadres et tapis. La taille des magasins suit celle du vrai bâtiment (largeur de la vitrine et profondeur mesurées sur la carte), d'une petite boutique de 6 m à un grand restaurant. Les chaises sont solides : on ne les traverse plus (sauf pour s'asseoir). La police vous suit à l'intérieur.

Le bus et le tram se prennent aussi légalement, sans étoile. Les bus suivent les vraies lignes Naolib (C1, C2, C3, C6, C8, C9, C20, 4, 10, 11, 12, 23, 26…) et s'arrêtent aux vrais arrêts, annoncés à bord comme les stations du tram ; on peut aussi leur faire signe. Chaque arrêt a son poteau Naolib (nom et lignes desservies) et, quand il en existe un, son abri. Les trois modèles de tram roulent sur leurs vraies lignes : Citadis X05 sur la 1 (et sur la 3 depuis septembre 2026), Incentro et TFS sur la 2 et la 3. Sur la carte, les lignes de tram sont dans leur couleur (1 vert, 2 rouge, 3 bleu) et chaque bus ou tram porte son numéro de ligne. Si la police vous recherche, le conducteur refuse de vous prendre. En passager, la vue poursuite reste à l'intérieur du véhicule, derrière vous. On peut voler un tram même en marche : le conducteur est éjecté et la rame s'arrête.

Quand la voie du tram passe au-dessus de l'eau, elle est posée sur un pont (tablier et garde-corps) où l'on peut marcher et rouler. Les petites pièces d'eau sont des bassins en pierre et non plus des trous ; la fontaine de la place Royale (bassin, quatre fleuves assis, vasque, statue de Nantes au trident) et une fontaine à deux vasques sur balustre place Graslin (mascarons, jet au sommet) sont modélisées ; l'eau qui jaillit et retombe est faite de gouttes animées (`splash()` dans `js/world.js`). Les péniches amarrées sur l'Erdre et la Loire (empreintes OpenStreetMap) ont coque, cabine, timonerie et jardinières.

Les feux et panneaux qui tombaient sur la chaussée (carrefours) sont repoussés sur le trottoir, ou retirés s'il n'y a pas la place. Aucun poteau, feu, arbre, lampadaire, panneau ou abri n'est posé sur les voies de tram. Les trams freinent devant une voiture engagée sur la voie et repoussent celles qui la touchent ; les abris d'arrêt sont solides. La police ne traverse plus votre voiture quand vous l'avez laissée : elle la pousse et l'abîme. Les voitures du trafic ne se traversent plus, même pour se débloquer.

La Lamborghini (400 km/h) est réservée au créateur : elle demande un code, une seule fois par navigateur.

Dans l'onglet Parcours, il n'y a ni police ni aucun autre véhicule (ni circulation, ni bus, ni tram, ni vélo, ni voiture garée) et les limitations sont indicatives : tous les parcours peuvent être terminés, les étoiles dépendent du temps.

## Modifier le jeu

- Voitures : tableau `CARS` dans `js/cars.js`, faces avant et arrière dans `js/faces.js`.
- Altitudes et enseignes : `data/plus.js`, produit par `tools/build_plus.py`. Relief : `js/relief.js`, enseignes : `js/signs.js`, personnage et vie : `js/foot.js`, corps et animations : `js/people.js`, dégâts et eau : `js/damage.js`.
- Motos, vélo, tram et voiture de police volée : `js/rides.js`. Empreinte du code créateur : `CODE` dans `js/ui.js`.
- Bus : `js/bus.js`. Vitrines et portes : `js/shops.js`. Intérieurs : `js/inside.js` (dimensions des pièces dans `DIM`). Force du dérapage : `drift()` dans `js/physics.js`.
- Tramway et voyage en passager : `js/ride.js` (Citadis X05, Incentro, TFS ; affectation par ligne : `FLEET`). Bus : livrée Naolib dans `js/bus.js`, lignes réelles dans `data/bus.js` (produit par `tools/build_bus.py` depuis les relations OSM route=bus) et `js/lines.js`. Abris et poteaux d'arrêt : `shelter` et le bloc « arrêts de bus » dans `js/world.js`.
- Grands monuments (`js/monuments.js`) : théâtre Graslin, basilique Saint-Nicolas, cathédrale, église Sainte-Croix, basilique Saint-Donatien, tour Bretagne, gare, tour LU, château des ducs de Bretagne (on entre dans la cour par le pont et le châtelet), cours Cambronne, monument aux 50 Otages, pont de la Motte Rouge, pont Saint-Mihiel (absent des rues OpenStreetMap car piéton : praticable grâce à `dry`), escorteur Maillé-Brézé, église Notre-Dame de Bon-Port, La Cigale, passage Pommeraye (on le traverse à pied ; paliers et marches : `marches()` dans `js/relief.js`), Anneaux de Buren et les deux grues Titan. Bombé des ponts : `motte()` et `bosse()` dans `js/relief.js`. Modèles détaillés posés sur l'empreinte OpenStreetMap, proportions relevées sur photos, construits à l'approche et éclairés la nuit. La table `DEF` donne pour chacun les bâtiments remplacés, l'axe, l'origine et la porte.
- Bâtiments : formes de toit, ardoise ou tuile, matériau et couleur des murs viennent d'OpenStreetMap quand ils y sont (`bx`, `bcol` dans `data/nantes.js`) ; sinon tuffeau et ardoise dans le centre, lucarnes et cheminées.
- Police et points de poursuite : `js/police.js`. Maniabilité : `GRIP` et `TURN`, reprises : `PUNCH` (voitures, motos) et `PBUS` (bus) dans `js/physics.js`. Fontaines : `fountains()` dans `js/world.js`, péniches : `barge()` dans `js/world.js`. Sauts : `air()` dans `js/game.js`.
- Argent, vol de passants, passants qui ripostent, cartes des restaurants : `js/life.js` (plats par cuisine dans `D`). Cuisines : `data/cuisine.js`, produit par `tools/build_cuisine.py`. Nage : `paddle()` dans `js/foot.js`.
- Parcours : tableau `R` dans `tools/build_data.py`. Le script a besoin des extraits OpenStreetMap au format JSON Overpass (`roads`, `bld`, `nodes`, `areas`, `rel`, `extra`, et `busways` pour les voies réservées aux bus) ; la zone se règle avec la variable `BBOX` (sud, ouest, nord, est). Bord du monde : `outside()` dans `js/map.js`.

## Crédits

Carte : © contributeurs OpenStreetMap, licence ODbL. Altitudes : IGN, RGE ALTI, licence ouverte Etalab 2.0. Moteur 3D : three.js, licence MIT.
Les marques citées appartiennent à leurs propriétaires ; projet sans lien avec elles.
