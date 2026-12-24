// Physique de chaque joueur : teint 0 (très clair) à 5 (très foncé), coupe, couleur des cheveux, barbe 0 à 2, taille, puis réglages du visage.
// cheveux : 0 noir 1 brun foncé 2 châtain 3 châtain clair 4 blond 5 roux 6 gris 7 platine · tip/ta : couleur et force des mèches · rec : front dégarni
// visage : sh forme (o ovale, r rond, s carré, l long, t triangulaire, i triangle inversé, d losange), n nez large, nl nez long, lp lèvres, mw bouche, ch menton long, cw mâchoire, fh front, bh sourcils hauts, hu bosse du nez, af/as morphologie, eye 1 bleu 2 vert 3 noisette
window.LOOKS=(()=>{const T=`
Lamine Yamal:2.5 curltop 0 .35 180 tip=4 ta=.9 sh=i n=.35 nl=-.1 lp=.75 cw=-.45 ch=.15 bh=.15 af=.55 eye=3 young=1
Marcus Rashford:4.1 braids 0 .8 186 sh=o n=.35 lp=.6 cw=-.2 af=.85
Pedri:1.7 fringe 0 .5 174 sh=l n=.1 nl=.45 hu=.35 ch=.3 cw=-.3 eye=3
Robert Lewandowski:1.5 short 1 .5 185 sh=s cw=.4 nl=.2 fh=.3 eye=1
Frenkie de Jong:.8 slick 4 .3 181 sh=l nl=.4 cw=-.15 eye=1
Raphinha:2.8 crop 0 .7 176 sh=i n=.3 lp=.3 af=.25
Joan García:1.2 short 1 .3 191 sh=o
Kylian Mbappé:3.5 crop 0 .3 178 sh=r n=.45 lp=.55 fh=.35 ch=-.2 af=.8
Vinícius Júnior:4.9 curltop 0 .5 176 sh=o n=.5 lp=.7 af=1 mw=.4
Jude Bellingham:2.8 curlfade 0 .3 186 sh=s n=.25 lp=.45 cw=.2 af=.4
Arda Güler:1.3 quiff 0 0 175 sh=o nl=.25 cw=-.3 lp=.2 eye=3 young=1
Trent Alexander-Arnold:2.8 fade 0 .3 180 sh=o n=.3 lp=.4 af=.45
Federico Valverde:1.4 short 0 .6 182 sh=l nl=.35 cw=.1 eye=3
Thibaut Courtois:.9 short 2 .8 200 sh=l nl=.3 ch=.35
Erling Haaland:.3 slick 4 0 195 sh=s cw=.45 nl=.1 fh=.35 bh=-.2 lp=.15 ch=.2 eye=1
Rayan Cherki:2.2 curlfade 0 1.5 177 sh=r n=.3 lp=.45 af=.2 eye=3
Phil Foden:.8 crop 2 0 171 sh=r ch=-.1 eye=1
Tijjani Reijnders:2.3 slick 0 .5 185 sh=o as=.35 n=.15
Bernardo Silva:1.5 short 0 1.4 173 sh=l nl=.35 cw=-.2
Rúben Dias:1.4 short 1 1 187 sh=s cw=.35
Gianluigi Donnarumma:1.3 wavy 1 1.2 196 sh=s cw=.25 eye=2
Dominik Szoboszlai:1 long 0 1 186 sh=s cw=.3 eye=1
Mohamed Salah:2.6 fade 0 2 175 sh=o n=.3 nl=.2 lp=.2 sz=1.25
Florian Wirtz:.9 fringe 2 .1 177 sh=o cw=-.15 eye=1
Alexis Mac Allister:.9 buzz 4 1.1 176 sh=o eye=1
Hugo Ekitiké:4.6 twists 0 .3 190 sh=l n=.4 lp=.5 af=.9
Virgil van Dijk:3.2 tied 0 .9 195 sh=s cw=.3 n=.3 af=.55
Alisson:1.2 slick 1 2 193 sh=s cw=.2 eye=1
Declan Rice:1 short 1 .6 188 sh=s cw=.3 eye=1
Martin Ødegaard:.4 slick 4 0 178 sh=i cw=-.2 nl=.2 eye=1
Bukayo Saka:5 fade 0 .4 178 sh=r n=.55 lp=.6 af=1
Eberechi Eze:4.7 dreads 1 .6 178 sh=o n=.5 lp=.55 af=1
Viktor Gyökeres:.9 slick 4 .5 189 sh=s cw=.35 eye=1
Gabriel Magalhães:3.5 fade 0 .5 190 sh=s n=.35 af=.4
David Raya:1.3 slick 0 1 183 sh=o
Cole Palmer:.8 crop 2 .1 189 sh=l cw=-.1 n=.2 eye=1
Enzo Fernández:1.4 fade 1 .3 178 sh=o nl=.2
Reece James:3.1 curlfade 0 1.7 179 sh=s af=.6 n=.3
João Pedro:3.4 fade 0 .4 182 sh=o af=.5 n=.3
Pedro Neto:1.8 short 0 .8 172 sh=o
Moisés Caicedo:4.7 buzz 7 .1 178 sh=r n=.5 lp=.5 af=.95
Robert Sánchez:1.3 short 1 1 197 sh=s
Kieran Trippier:1 curlfade 2 .9 173 sh=o
Bruno Guimarães:2 fade 0 .7 182 sh=s n=.15
Anthony Gordon:.8 wavy 3 .2 183 sh=i nl=.25 eye=1
Sandro Tonali:1.2 slick 0 .9 181 sh=o eye=2
Nick Woltemade:.9 wavy 4 .7 198 sh=l nl=.25 eye=1
Harvey Barnes:.9 fringe 3 .3 174 sh=o
Nick Pope:.8 short 2 1 191 sh=l
Pedro Porro:1.6 buzz 0 .3 173 sh=o
James Maddison:.9 short 1 .6 175 sh=o eye=1
Mohammed Kudus:4.9 curlfade 0 .6 177 sh=r n=.55 lp=.6 af=1
Xavi Simons:2.7 dreads 1 .2 179 sh=i n=.25 lp=.35 af=.35
Dominic Solanke:2.9 curlfade 0 1.2 187 sh=o af=.65
Cristian Romero:1.7 fade 0 1.3 185 sh=o
Guglielmo Vicario:1.1 short 1 1 194 sh=l
Lucas Digne:1 short 3 .5 178 sh=o eye=1
Youri Tielemans:2.2 crop 0 1.1 176 sh=r
Emiliano Buendía:1.5 fade 0 1.3 172 sh=o
Morgan Rogers:3.2 fade 0 .7 187 sh=o af=.65
Ollie Watkins:3.9 twists 0 .8 180 sh=o af=.75
John McGinn:.9 short 1 .9 178 sh=s rec=.2
Emiliano Martínez:1.2 short 1 1.2 195 sh=l
Bruno Fernandes:1.5 short 0 1.4 179 sh=l nl=.25 cw=-.1
Bryan Mbeumo:3.9 bald 0 2 171 sh=r af=.95 n=.5
Matheus Cunha:2.9 curlfade 1 .9 183 sh=o af=.15
Benjamin Šeško:1.2 fade 1 .2 195 sh=s cw=.2
Mason Mount:1 short 2 .8 181 sh=o
Kobbie Mainoo:4.4 curly 0 .2 180 sh=o af=.65 young=1
Kaoru Mitoma:1.5 fringe 0 0 178 sh=o as=.95
James Milner:.8 short 2 .4 175 sh=s rec=.3
Danny Welbeck:4.8 curlfade 0 .4 185 sh=l af=.95 n=.45
Carlos Baleba:5 fade 0 .2 179 sh=r af=1 n=.5
Yankuba Minteh:5 twists 0 .2 180 sh=o af=1 n=.5
Bart Verbruggen:.6 short 4 .2 193 sh=l eye=1
Morgan Gibbs-White:3 curlfade 0 1 178 sh=o af=.4
Elliot Anderson:.7 short 3 .2 179 sh=o
Callum Hudson-Odoi:4.7 fade 7 .9 182 sh=o af=.9 n=.4
Chris Wood:.9 short 2 1.4 191 sh=s
Murillo:2.3 crop 0 .9 184 sh=r af=.75 n=.45
Jean-Philippe Mateta:4.5 bald 0 1.4 192 sh=l af=.95 n=.5
Ismaïla Sarr:5 curlfade 0 .4 185 sh=l af=1 n=.45
Marc Guéhi:5 curlfade 0 .6 182 sh=r af=1 n=.5
Adam Wharton:.8 short 3 .8 182 sh=o eye=1
Daichi Kamada:1.4 fringe 0 0 184 sh=o as=.95
Antoine Semenyo:4.4 braids 0 1.4 185 sh=o af=.95 n=.5
Justin Kluivert:3.9 curlfade 0 1 171 sh=o af=.6
Evanilson:3.6 fade 0 .4 183 sh=o af=.55
Andreas Pereira:1.9 fade 0 .6 178 sh=o
Alex Iwobi:4 fade 0 1.5 183 sh=r af=1 n=.5
Raúl Jiménez:2 short 0 1.3 190 sh=s nl=.2
Bernd Leno:.9 slick 2 1 190 sh=o
Jarrod Bowen:.9 short 4 1 175 sh=o
Lucas Paquetá:2 slick 0 1.5 180 sh=i af=.3
Tomáš Souček:.9 short 3 .5 192 sh=l nl=.35
Niclas Füllkrug:.9 short 1 .5 189 sh=s cw=.3
Aaron Wan-Bissaka:4.6 braids 0 .5 183 sh=l af=1 n=.45
Jack Grealish:1 slick 2 .9 180 sh=s cw=.15 eye=1
Iliman Ndiaye:3.1 fade 1 .8 180 sh=o af=.85
Beto:5 fade 0 .8 194 sh=l af=1 n=.5
James Tarkowski:.8 buzz 2 1.6 185 sh=s rec=.4
Jordan Pickford:.7 short 3 .9 185 sh=o
Granit Xhaka:1.3 fade 0 1.2 186 sh=s cw=.25
Enzo Le Fée:1 short 2 .5 170 sh=o
Kyle Walker:3 curlfade 0 1 183 sh=s af=.6
Joshua Kimmich:.8 wavy 3 .5 177 sh=i nl=.25 cw=-.1 eye=1
Michael Olise:3.3 tied 0 .9 184 sh=l n=.35 lp=.5 cw=-.2 af=.6
Harry Kane:.9 slick 3 1.1 188 sh=l cw=.3 ch=.45 mw=-.1 fh=.2 eye=1
Luis Díaz:3.3 curlfade 0 .3 180 sh=d n=.35 lp=.35 cw=-.25 af=.35
Jamal Musiala:2.8 curlfade 1 0 184 sh=l n=.25 lp=.4 cw=-.35 af=.4 young=1
Serge Gnabry:3 braids 0 1.1 176 sh=o af=.5
Manuel Neuer:.6 short 4 .3 193 sh=s cw=.3 eye=1
Alejandro Grimaldo:1.5 buzz 0 .7 171 sh=o
Patrik Schick:1 short 2 1 191 sh=l nl=.2
Exequiel Palacios:1.5 fade 2 .5 177 sh=o
Jonas Hofmann:1.2 short 1 .5 176 sh=o
Malik Tillman:3.2 curlfade 0 .3 187 sh=o af=.45
Julian Brandt:.7 slick 4 .2 185 sh=o eye=1
Serhou Guirassy:4.9 buzz 0 .7 187 sh=s af=.95 n=.5
Karim Adeyemi:2.9 curltop 0 .3 180 sh=o af=.7
Marcel Sabitzer:1.3 tied 1 .9 177 sh=s eye=1
Nico Schlotterbeck:.9 short 2 .2 191 sh=l
Gregor Kobel:.8 slick 2 .7 195 sh=s
David Raum:.9 wavy 3 1 180 sh=o
Willi Orbán:1 short 1 .6 186 sh=s
Christian Eriksen:.8 short 4 .4 182 sh=o rec=.25 eye=1
Vincenzo Grifo:1.5 slick 0 1.2 180 sh=o
Matthias Ginter:.8 short 3 .3 191 sh=o
Andrej Kramarić:1 crop 2 .9 177 sh=o
Oliver Baumann:.8 short 2 .7 187 sh=o rec=.2
Julián Álvarez:1.2 curly 2 .4 170 sh=o nl=.25 cw=-.1
Antoine Griezmann:1 short 2 .4 176 sh=i nl=.2 eye=1
Álex Baena:1.5 short 0 1.3 174 sh=o
Koke:1.2 short 1 1 176 sh=l rec=.2
Alexander Sørloth:.7 short 4 .5 195 sh=s cw=.25 eye=1
Giuliano Simeone:1.3 wavy 1 .4 178 sh=l
Jan Oblak:.8 short 3 .5 188 sh=l
Nico Williams:4.6 twists 0 .3 181 tip=4 ta=.9 sh=o af=.9 n=.45 lp=.55 sz=1.7
Iñaki Williams:4.9 curlfade 0 1.4 186 sh=o af=.95 n=.45
Oihan Sancet:1.2 crop 0 .7 188 sh=l
Unai Simón:1.1 short 1 1 190 sh=l
Isco:1.2 short 0 1.8 176 sh=r
Antony:2.9 fade 0 .6 174 tip=4 ta=.3 sh=o af=.35 n=.3
Giovani Lo Celso:1 short 2 .9 177 sh=l nl=.35
Takefusa Kubo:1.3 fringe 1 0 173 sh=r as=.95
Mikel Oyarzabal:1.1 short 1 1 181 sh=l nl=.25
Alexis Sánchez:2.2 fade 0 .7 169 sh=s as=.25
Iago Aspas:1.1 short 1 .3 176 sh=l rec=.4
Borja Iglesias:1.4 buzz 0 2 187 sh=o
Dani Parejo:1.4 short 0 1.4 182 sh=l
Gerard Moreno:1.4 short 2 .4 180 sh=o
José Gayà:1.5 short 1 1.5 172 sh=o
Santi Cazorla:1.9 short 0 .6 168 sh=r rec=.35
Salomón Rondón:3.5 buzz 0 1 189 sh=s af=.7 n=.5
Isi Palazón:1.4 short 0 1.6 169 sh=o
Axel Witsel:2.7 afro 2 .7 186 sh=s af=.5
Cristhian Stuani:1.4 short 1 1.2 186 sh=s
Daley Blind:.9 slick 2 1.2 180 sh=o
Vitinha:1.4 wavy 0 .9 172 sh=o nl=.15 cw=-.1 lp=.2 eye=3
Achraf Hakimi:2.6 curltop 0 .9 181 sh=o nl=.2 n=.2 lp=.3 af=.15 sz=.6
Ousmane Dembélé:4.1 fade 0 .7 178 sh=l n=.35 lp=.45 cw=-.35 af=.85
Khvicha Kvaratskhelia:1.1 short 1 1.4 183 sh=l nl=.45 hu=.3 cw=-.1 eye=3
Désiré Doué:3.3 curltop 0 .3 181 sh=o n=.4 lp=.55 af=.85 young=1 tip=4 ta=.6
João Neves:1.3 wavy 2 .4 174 sh=r n=.1 eye=3 young=1
Lucas Chevalier:.9 short 2 .5 189 sh=o
Mason Greenwood:2.4 fade 0 .6 181 sh=o af=.45
Pierre-Emerick Aubameyang:3.2 curlfade 0 1.1 187 sh=l af=.65
Adrien Rabiot:1.1 slick 3 .9 191 sh=l nl=.3
Angel Gomes:4 twists 0 .7 168 sh=o af=.75
Gerónimo Rulli:1.1 short 1 1.4 189 sh=o
Aleksandr Golovin:.9 short 3 .2 178 sh=i
Paul Pogba:4.8 buzz 7 .9 191 sh=l af=.95 n=.4 lp=.5
Takumi Minamino:1.3 long 0 .1 174 sh=o as=.95
Folarin Balogun:4.8 twists 0 .4 178 sh=o af=.95
Maghnes Akliouche:1.6 curly 1 .1 183 sh=l sz=1.3
Ansu Fati:4.8 twists 0 .2 178 sh=r af=.95
Olivier Giroud:1.2 quiff 0 2 193 sh=s cw=.25 ch=.2 eye=1
Corentin Tolisso:2.9 fade 0 1.6 181 sh=o af=.35
Nicolás Tagliafico:1.2 slick 1 1.2 172 sh=o
Malick Fofana:4.2 afro 0 0 173 sh=o af=1 n=.5
Florian Thauvin:1 quiff 2 .5 179 sh=l
Terem Moffi:4.6 twists 0 1.2 188 sh=o af=1
Dante:3.6 afro 0 .9 189 sh=o af=.7 n=.4
Breel Embolo:4.9 curlfade 0 .7 187 sh=s af=.95
Romain Del Castillo:1.8 short 0 1 176 sh=o
Francis Coquelin:1.1 buzz 1 .8 177 sh=o
Jack Hinshelwood:.7 short 3 0 180 sh=o
Dan Ndoye:3.1 fade 0 .4 183 sh=l af=.6
Yéremy Pino:1.8 curltop 2 .6 172 sh=o
Marcus Tavernier:2.8 curlfade 0 .5 178 sh=o af=.45
Ryan Christie:.8 wavy 1 1.2 178 sh=o
Adam Smith:1 short 1 1 180 sh=s rec=.2
Mikkel Damsgaard:.7 short 4 .4 180 sh=o rec=.15
Igor Thiago:3.7 bald 0 2 191 sh=s af=.7
Kevin Schade:2.7 curlfade 0 1 185 sh=o af=.65
Jordan Henderson:.9 short 2 1.3 182 sh=o
Keane Lewis-Potter:.7 wavy 4 .4 170 sh=o
Nathan Collins:.7 wavy 3 .6 193 sh=l
Harry Wilson:.8 short 1 1 173 sh=o
Emile Smith Rowe:1.1 short 4 .2 182 sh=o
Antonee Robinson:3.4 braids 0 .8 183 sh=o af=.45
Crysencio Summerville:4.3 braids 0 .4 174 sh=o af=.9
Dwight McNeil:1 short 1 .5 183 sh=o
Kiernan Dewsbury-Hall:.9 short 2 .9 178 sh=o
João Gomes:2.6 fade 0 .4 176 sh=o af=.2
Jean-Ricner Bellegarde:4.7 fade 0 .6 170 sh=r af=.9
Jørgen Strand Larsen:.8 wavy 2 .3 193 sh=s
Hwang Hee-chan:1.4 fade 0 .1 177 sh=s as=.95
André:3.2 fade 0 .5 176 sh=o af=.4
Toti Gomes:5 fade 0 .6 187 sh=o af=1
Daniel James:1.2 wavy 1 .3 170 sh=i
Ao Tanaka:1.4 wavy 0 .2 180 sh=o as=.95
Dominic Calvert-Lewin:2.7 buzz 0 1.6 187 sh=s af=.3
Brenden Aaronson:.6 short 3 0 178 sh=o
Ethan Ampadu:2.6 curltop 1 .7 183 sh=o af=.45
Pascal Struijk:1.4 fringe 0 .9 190 sh=s
Wilson Isidor:3 fade 0 .6 186 sh=o af=1
Noah Sadiki:4.9 fade 0 .1 177 sh=r af=1
Chemsdine Talbi:2.3 curlfade 0 .2 178 sh=o
Dan Ballard:.6 short 2 1 187 sh=s
Josh Cullen:.7 short 2 .9 175 sh=o
Zian Flemming:1 fringe 4 .2 185 sh=s
Lyle Foster:4.5 fade 0 .5 185 sh=o af=.85
Jaidon Anthony:4.3 fade 0 .8 183 sh=o af=.5
Hannibal Mejbri:2.3 dreads 1 .6 184 sh=l
Ibrahim Maza:1.8 curltop 0 .2 180 sh=o as=.3
Felix Nmecha:3.5 curlfade 1 .7 190 sh=l af=.75
Xaver Schlager:.8 long 4 .2 174 sh=o
Christoph Baumgartner:.9 quiff 3 .2 180 sh=o
Yan Diomande:4.9 dreads 0 0 180 sh=o af=1
Rômulo:3.2 fade 0 .6 193 sh=o af=.4
Angelo Stiller:.9 wavy 2 .1 183 sh=o
Maximilian Mittelstädt:.9 short 3 .5 180 sh=o
Deniz Undav:1.6 fade 0 1.7 179 sh=r
Chris Führich:.9 slick 4 .2 181 sh=o
Ermedin Demirović:1 slick 2 1 185 sh=s
Atakan Karazor:1.6 curlfade 0 1.1 191 sh=s
Can Uzun:1.4 curlfade 0 .3 186 sh=o
Farès Chaïbi:1.7 curltop 0 .9 183 sh=o
Mario Götze:1 short 3 .4 176 sh=r
Jonathan Burkardt:.8 short 3 .5 181 sh=o
Ritsu Doan:1.5 short 4 .4 172 sh=o as=.95
Robin Koch:.7 slick 4 .6 191 sh=l
Christian Günter:.9 slick 2 .7 185 sh=o
Lucas Höler:.9 slick 3 1 184 sh=s
Maximilian Eggestein:.9 crop 1 .2 181 sh=o
Junior Adamu:4.8 fade 0 .3 183 sh=o af=.95
Tim Lemperle:.8 short 1 .5 187 sh=o
Grischa Prömel:.9 slick 2 1 185 sh=s
Bazoumana Touré:5 twists 0 0 173 sh=o af=1
Fisnik Asllani:1.1 short 1 .4 191 sh=o
Ozan Kabak:1.5 short 0 1 187 sh=s
Joakim Mæhle:1.1 slick 1 .4 185 sh=o
Mohamed Amoura:2.4 curlfade 0 .6 170 sh=o
Patrick Wimmer:.7 wavy 3 .4 183 sh=o
Lovro Majer:.9 slick 2 .7 178 sh=o
Denis Vavro:.9 buzz 2 1.2 189 sh=s
Kevin Stöger:1 short 0 1.2 175 sh=o
Tim Kleindienst:1 short 1 1.3 194 sh=s
Franck Honorat:1.4 short 1 1.7 180 sh=o af=.25
Rocco Reitz:.7 short 4 .2 176 sh=o
Robin Hack:.9 short 2 .5 176 sh=o
Nico Elvedi:1 fringe 3 .1 189 sh=o
Nadiem Amiri:1.9 fade 0 1 180 sh=o
Lee Jae-sung:1.4 short 0 .1 180 sh=o as=.95
Paul Nebel:1 short 1 .9 169 sh=o
Benedict Hollerbach:1 curly 3 .1 181 sh=o
Kaishu Sano:1.6 fringe 0 0 176 sh=o as=.95
Dominik Kohr:1 short 1 .5 183 sh=s
Romano Schmid:.9 short 2 .9 168 sh=o
Mitchell Weiser:.9 short 5 .7 177 sh=o
Marco Grüll:.9 slick 4 .2 182 sh=o
Jens Stage:.6 slick 4 .7 187 sh=s
Justin Njinmah:2.8 crop 0 .5 184 sh=o af=.65
Marco Friedl:1 wavy 1 .5 187 sh=o
Christopher Trimmel:1.1 short 1 1.1 189 sh=s
Rani Khedira:1.5 short 0 1.6 189 sh=o
Andrej Ilić:.9 short 2 .6 189 sh=o
Oliver Burke:1.2 curlfade 1 .4 188 sh=s af=0
Aljoscha Kemlein:.8 wavy 2 .1 185 sh=o
Danilho Doekhi:3.7 fade 0 .7 190 sh=o af=.6
Fredrik Jensen:.6 short 3 .5 183 sh=o
Dimitrios Giannoulis:1.3 tied 0 .9 174 sh=o
Alexis Claude-Maurice:3.6 curlfade 0 .9 174 sh=o af=.65
Phillip Tietz:.9 buzz 3 .5 190 sh=s
Elvis Rexhbeçaj:1 short 1 .9 182 sh=o
Jeffrey Gouweleeuw:.9 buzz 2 1 187 sh=s rec=.3
Jean-Luc Dompé:4.8 bald 0 .9 170 sh=o af=.75
Fábio Vieira:1.4 short 1 .6 170 sh=l
Miro Muheim:1.1 buzz 2 .2 182 sh=o
Ransford Königsdörffer:2.6 curltop 1 .4 183 sh=o af=.4
Jonas Meffert:1.1 short 1 1 186 sh=o
Albert Sambi Lokonga:4.8 afro 0 .5 183 sh=l af=.9
Florian Kainz:.8 slick 4 .3 176 sh=o
Jan Thielmann:.8 wavy 2 .1 178 sh=o
Linton Maina:4 curlfade 0 .4 173 sh=o af=.65
Said El Mala:2.1 wavy 0 .1 187 sh=l
Eric Martel:1 curltop 2 .2 188 sh=o
Timo Hübers:.9 wavy 4 .1 190 sh=s
Adrian Beck:.9 short 2 .6 187 sh=o
Jan Schöppner:.7 short 3 .6 190 sh=o
Marvin Pieringer:.8 short 3 .5 191 sh=o
Mathias Honsak:.9 quiff 1 .3 188 sh=o
Budu Zivzivadze:1.1 short 5 1.8 189 sh=s
Patrick Mainka:.8 slick 2 1.2 194 sh=s
Eric Smith:.6 slick 4 .7 192 sh=o
Jackson Irvine:.8 long 2 1 189 sh=l
Danel Sinani:1.4 wavy 1 1 185 sh=o
Andréas Hountondji:4.3 fade 0 .6 190 sh=l af=.85
Martijn Kaars:1 short 1 .2 186 sh=o
Hauke Wahl:.9 slick 3 1 189 sh=s
Alex Berenguer:1.2 short 1 1 175 sh=o
Mikel Vesga:1.1 short 1 1 191 sh=l
Yeray Álvarez:1 short 1 1.5 182 sh=o
Alberto Moleiro:1.7 fringe 0 .1 174 sh=r
Georges Mikautadze:1.2 crop 0 .9 176 sh=o
Tajon Buchanan:4.9 twists 0 .4 183 sh=o af=.95
Santi Comesaña:1.1 short 1 .6 188 sh=l
Cucho Hernández:2.4 slick 0 .4 175 sh=o af=.45
Abde Ezzalzouli:2.3 wavy 1 .9 177 sh=l
Marc Bartra:1.5 wavy 0 .3 184 sh=o eye=1
Brais Méndez:1.5 fade 0 1.5 187 sh=l
Sergio Gómez:.9 short 3 .2 171 sh=o
Ander Barrenetxea:1.2 quiff 0 .4 178 sh=o
Igor Zubeldia:1.1 short 1 1 181 sh=o
Rubén Vargas:2 buzz 0 .3 179 sh=o
Isaac Romero:1.3 short 0 .7 184 sh=o
Djibril Sow:3.4 buzz 0 .9 184 sh=o af=.65
Chidera Ejuke:4.5 curltop 0 .5 176 sh=o af=1 tip=4 ta=.7
Nemanja Gudelj:1.2 slick 2 .9 187 sh=s
André Almeida:1.4 short 0 .7 176 sh=o
Javi Guerra:1.2 wavy 1 .2 187 sh=l
Hugo Duro:1.3 short 1 .8 182 sh=o
Diego López:1.3 short 1 .3 178 sh=o
Luis Rioja:1.3 short 0 1 176 sh=o
Óscar Mingueza:1.1 tied 3 1.5 184 sh=o
Williot Swedberg:.8 fringe 2 0 186 sh=o
Ilaix Moriba:5 twists 0 .3 185 sh=r af=1
Fran Beltrán:1.2 crop 1 .5 172 sh=o
Yáser Asprilla:4.4 fade 0 .3 186 sh=o af=.85
Viktor Tsygankov:.4 short 5 .3 178 sh=o
Iván Martín:1.2 short 1 .7 178 sh=o
Aimar Oroz:1.1 short 1 .5 177 sh=l
Rubén García:1.2 short 1 1 171 sh=o
Moi Gómez:1.2 short 1 1 175 sh=o
Ante Budimir:1 short 1 1 190 sh=l rec=.2
Lucas Torró:1.1 short 1 1 190 sh=o
Alejandro Catena:1.2 short 1 1 194 sh=s
Unai López:1.1 short 1 .8 168 sh=o
Jorge de Frutos:1.2 short 1 .6 173 sh=o
Álvaro García:1.3 short 1 .8 167 sh=o
Óscar Valentín:1.2 short 1 1 177 sh=o
Pathé Ciss:5 braids 0 .5 186 sh=l af=1
Sergi Darder:1.2 slick 2 1 180 sh=o rec=.35
Dani Rodríguez:1.2 short 1 1 178 sh=o rec=.3
Vedat Muriqi:1.2 buzz 0 1.4 194 sh=s cw=.3 rec=.45
Samú Costa:1.9 fringe 0 1.5 183 sh=o
Antonio Sánchez:1.3 short 1 .6 179 sh=o
Pablo Maffeo:1.2 short 2 .5 172 sh=o
Luis Milla:1.2 short 1 1 175 sh=o
Borja Mayoral:1.3 slick 1 1.3 182 sh=o
Mauro Arambarri:1.1 short 1 1 175 sh=s
Juanmi:1.3 short 0 1 172 sh=o
Christantus Uche:5 fade 0 .3 190 sh=o af=1
Djené:5 buzz 0 .8 178 sh=r af=1
Edu Expósito:1.2 short 1 .8 178 sh=o
Carlos Romero:1.2 short 1 .6 180 sh=o
Javi Puado:1.1 short 1 .7 177 sh=o
Pol Lozano:1.1 short 1 1 176 sh=o
Roberto Fernández:1.2 short 1 .7 186 sh=o
Leandro Cabrera:1.4 wavy 0 1 187 sh=s
Carlos Vicente:.9 short 5 1 178 sh=o
Carles Aleñá:1.4 wavy 0 .8 180 sh=o
Antonio Blanco:1.2 short 1 .6 176 sh=o
Toni Martínez:1 slick 5 .9 187 sh=o
Jon Guridi:1.1 bald 2 .3 179 sh=l
Víctor Parada:1.2 short 1 .6 184 sh=o
Josan:1.3 wavy 0 .9 175 sh=o
Marc Aguado:1.1 short 1 .5 179 sh=o
Rafa Mir:1.5 slick 0 1.3 191 sh=s
André Silva:1.4 slick 0 1 185 sh=o
Germán Valera:1.4 short 0 .4 174 sh=o
Pedro Bigas:1 short 2 1 182 sh=o
Carlos Álvarez:1.3 short 1 .2 168 sh=o
Pablo Martínez:1.2 short 1 1 181 sh=o
Roger Brugué:1.1 short 1 .7 178 sh=o
Iván Romero:1.3 short 0 .6 173 sh=o
Kervin Arriaga:4.6 fade 0 .6 191 sh=s af=.85
Unai Elgezabal:1.1 short 1 1 188 sh=s
Ilyas Chaira:2.2 curlfade 0 .7 182 sh=o
Federico Viñas:1.2 wavy 1 .9 180 sh=o
Alberto Reina:1.2 short 1 .7 185 sh=o
David Costas:1.4 slick 0 1.3 184 sh=o
Igor Paixão:3.1 crop 0 .6 168 sh=o af=.45
Amine Gouiri:1.8 crop 0 1.1 180 sh=o
Hákon Arnar Haraldsson:.5 short 7 0 180 sh=o
Romain Perraud:1 slick 1 .9 173 sh=o
Hamza Igamane:3.4 fade 0 .5 183 sh=l af=.4
Benjamin André:1.5 quiff 0 .9 180 sh=s
Osame Sahraoui:1.8 fade 0 .4 170 sh=o
Pavel Šulc:.8 fringe 4 .1 177 sh=o
Ernest Nuamah:4.9 curly 0 .5 178 sh=o af=1
Tanner Tessmann:.8 wavy 2 .4 188 sh=l
Sofiane Diop:3.1 curltop 0 .8 175 sh=o af=.4
Morgan Sanson:1.2 quiff 0 .3 180 sh=o
Jérémie Boga:4.8 curlfade 0 1.3 172 sh=r af=.95
Tanguy Ndombele:4.9 twists 0 .6 181 sh=r af=.95
Adrien Thomasson:1.2 slick 0 .9 177 sh=o
Odsonne Édouard:5 fade 0 .5 187 sh=o af=1
Wesley Saïd:3.4 fade 0 1 171 sh=o af=.4
Andy Diouf:4.4 twists 0 .4 187 sh=l af=.8
Malang Sarr:5 fade 0 .6 182 sh=o af=1
Ludovic Blas:4 fade 0 1 180 sh=o af=.65
Quentin Merlin:1 short 2 .5 174 sh=o
Valentin Rongier:1.1 short 1 1 172 sh=o
Esteban Lepaul:1.1 short 1 .4 177 sh=o
Mousa Al-Tamari:1.9 short 0 1 176 sh=o
Sebastian Nanasi:.8 wavy 2 .1 178 sh=o
Valentín Barco:1 short 4 .1 172 sh=r
Diego Moreira:2.6 curlfade 0 .2 179 sh=o af=.25
Julio Enciso:2 fade 0 .3 173 sh=o
Joaquín Panichelli:1.1 short 2 .6 187 sh=o
Guéla Doué:4.6 curlfade 0 .2 187 sh=o af=.85
Yann Gboho:4.8 twists 0 .5 170 sh=o af=.95
Aron Dønnum:.6 slick 4 .8 180 sh=o
Frank Magri:4.8 fade 0 .6 183 sh=o af=.95
Santiago Hidalgo:1.3 short 1 .3 180 sh=o
Cristian Cásseres Jr.:3.6 fade 0 .4 176 sh=o af=.55
Charlie Cresswell:.6 wavy 4 .2 190 sh=s
Kamory Doumbia:5 fade 0 .1 170 sh=r af=1
Ludovic Ajorque:2 short 0 1.2 197 sh=l
Hugo Magnetti:1.1 short 1 .9 175 sh=o
Mahdi Camara:4.9 fade 0 .8 178 sh=o af=.95
Bradley Locko:4.9 twists 0 .3 183 sh=o af=1
Matthis Abline:.9 short 2 .3 182 sh=o
Johann Lepenant:1 wavy 2 .4 176 sh=o
Mostafa Mohamed:2.2 short 0 .9 185 sh=s
Ignatius Ganago:5 fade 0 .6 179 sh=o af=1
Kelvin Amian:4.9 fade 0 .9 180 sh=o af=1
Hamed Junior Traorè:4.9 fade 0 .3 184 sh=o af=1
Lassine Sinayoko:5 fade 0 .6 183 sh=o af=1
Danny Namaso:4.9 braids 0 .4 185 sh=o af=1
Elisha Owusu:4.8 fade 0 .8 182 sh=o af=.95
Kévin Danois:4.6 curlfade 0 .1 185 sh=o af=.85
Clément Akpa:4.9 fade 0 .5 180 sh=o af=1
Ilan Kebbal:2.1 short 0 1 166 sh=o
Maxime Lopez:1.3 wavy 0 .8 167 sh=o
Jean-Philippe Krasso:4.6 twists 0 .7 187 sh=o af=.9
Willem Geubbels:4.8 fade 0 .3 185 sh=o af=.95
Pierre Lees-Melou:.9 short 2 1.1 185 sh=l
Lohann Doucet:1 short 2 .4 183 sh=o
Himad Abdelli:2.1 curlfade 0 .7 185 sh=o
Jacques Ekomié:4.8 fade 0 .4 175 sh=o af=.95
Sidiki Chérif:5 fade 0 0 185 sh=o af=1
Prosper Peter:5 fade 0 0 183 sh=o af=1
Haris Belkebla:1.8 short 0 1 177 sh=o
Jordan Lefort:1 short 2 1 185 sh=s
Yassine Kechta:2.2 curlfade 0 .5 180 sh=o
Abdoulaye Touré:4.9 fade 0 .9 188 sh=s af=.95
Issa Soumaré:5 twists 0 .2 184 sh=o af=1
Rassoul Ndiaye:4.9 fade 0 .4 181 sh=o af=1
Arouna Sangante:4.9 fade 0 .6 182 sh=o af=1
Gautier Lloris:1 short 1 .8 195 sh=l
Théo Le Bris:1 short 2 .4 178 sh=o
Laurent Abergel:1.2 short 1 1.2 172 sh=o rec=.2
Pablo Pagis:1 wavy 2 .2 182 sh=o
Tosin Aiyegun:4.9 fade 0 .5 182 sh=o af=1
Bamba Dieng:5 twists 0 .2 178 sh=o af=1
Montassar Talbi:1.7 short 0 1.2 190 sh=s
Gauthier Hein:.9 short 3 .8 169 sh=o
Jessy Deminguet:1 short 2 .9 172 sh=o
Habib Diallo:5 fade 0 .6 186 sh=o af=1
Cheikh Sabaly:5 fade 0 .3 178 sh=o af=1
Joël Asoro:4.9 fade 0 .6 177 sh=o af=.95
Koffi Kouao:5 fade 0 .4 180 sh=o af=1
Senne Lammens:.7 short 3 .4 193 sh=l
Matz Sels:.8 short 2 1 188 sh=o
Dean Henderson:.8 short 2 .7 188 sh=s
Đorđe Petrović:1 short 1 .6 194 sh=o
Caoimhín Kelleher:.7 short 2 .7 188 sh=o
Alphonse Areola:2.4 short 0 1 195 sh=o as=.3 af=.1
José Sá:1.4 slick 0 1.4 192 sh=s
Lucas Perri:1.5 short 0 1 197 sh=l
Robin Roefs:.7 short 4 .3 193 sh=o
Martin Dúbravka:.9 short 2 1 190 sh=s
Mark Flekken:.7 slick 3 1 194 sh=l
Péter Gulácsi:.9 short 2 .5 191 sh=o
Alexander Nübel:.9 slick 2 .8 193 sh=l
Kauã Santos:3 fade 0 .3 196 sh=o af=.35
Noah Atubolu:4.6 fade 0 .4 190 sh=o af=.9
Kamil Grabara:.8 short 2 .6 195 sh=s
Moritz Nicolas:.8 slick 2 .8 193 sh=o
Robin Zentner:.8 short 2 1 194 sh=s
Mio Backhaus:1.1 short 1 .1 194 sh=o as=.4
Frederik Rønnow:.6 short 3 .9 190 sh=s
Finn Dahmen:.8 short 2 .5 186 sh=o
Daniel Heuer Fernandes:1.2 short 0 1 188 sh=o
Marvin Schwäbe:.9 short 2 .9 190 sh=o
Diant Ramaj:1.1 short 1 .6 189 sh=o
Nikola Vasilj:1 short 1 1 193 sh=s
Luiz Júnior:1.8 short 0 .9 194 sh=o
Pau López:1.1 short 1 1 189 sh=l
Álex Remiro:1.1 short 1 1 191 sh=o
Odysseas Vlachodimos:1.3 short 0 1 190 sh=o
Julen Agirrezabala:1 short 2 .5 187 sh=o
Iván Villar:1.1 short 1 .8 184 sh=o
Paulo Gazzaniga:1.1 short 1 1 196 sh=l
Sergio Herrera:1.2 short 1 1.4 192 sh=s
Augusto Batalla:1.1 short 1 1 186 sh=o
Leo Román:1.2 short 1 .5 189 sh=o
David Soria:1.2 short 1 1.2 192 sh=l
Marko Dmitrović:1 short 1 1 194 sh=s
Antonio Sivera:1.2 short 1 1 184 sh=o
Matías Dituro:1.1 short 1 1 191 sh=s
Mathew Ryan:1 short 2 1 184 sh=o
Aarón Escandell:1.2 short 1 1 188 sh=o
Lukáš Hrádecký:.9 slick 1 1.4 192 sh=l
Berke Özer:1.3 short 0 .8 191 sh=o
Dominik Greif:.8 short 3 .5 197 sh=l
Yehvann Diouf:4.7 fade 0 .6 188 sh=o af=.9
Robin Risser:.9 short 2 .1 193 sh=o
Brice Samba:4.9 fade 0 1 187 sh=o af=.95
Mike Penders:.7 short 3 .1 200 sh=l
Guillaume Restes:1 short 2 .2 189 sh=o
Radosław Majecki:.8 short 2 .6 193 sh=o
Anthony Lopes:1.4 short 0 1.4 184 sh=o
Donovan Léon:4.6 buzz 0 1 187 sh=o af=.85
Obed Nkambadio:5 fade 0 .1 188 sh=o af=1
Hervé Koffi:5 fade 0 .5 187 sh=o af=1
Mory Diaw:4.9 fade 0 1 197 sh=l af=.95
Yvon Mvogo:4.8 fade 0 .7 189 sh=o af=.9
Jonathan Fischer:.8 short 3 .4 194 sh=o`,O={};
T.split('\n').forEach(l=>{const i=l.indexOf(':');if(i<0)return;const p=l.slice(i+1).trim().split(' '),o={skin:+p[0],hair:p[1],col:+p[2],beard:+p[3],ht:+p[4]};p.slice(5).forEach(q=>{const [k,v]=q.split('=');o[k]=isNaN(v)?v:+v;});O[l.slice(0,i)]=o;});return O;})();
