'use strict';
/* Vie en ville : argent du jeu, vol de passants, passants qui ripostent (1 sur 10), repas commandés au restaurant */
G.life = (() => {
  const L = { menu: null }, R = Math.random;
  if (typeof SAVE.money !== 'number') { SAVE.money = 50; save(); }
  const eur = n => (Math.round(n * 100) / 100).toFixed(2).replace('.', ',').replace(',00', '') + ' €';
  L.eur = eur;
  L.add = (n, why) => { SAVE.money = Math.max(0, Math.round((SAVE.money + n) * 100) / 100); save(); L.gain = { n, why, t: 2.4 }; if (n > 0) G.audio.blip(1320, .08, .12, 'sine'); };
  /* ---- vol ---- */
  /* passant le plus proche à portée de main : debout (vol à l'arraché) ou à terre (on fouille ses poches) */
  L.near = () => {
    const F = G.foot; if (!F.on || F.ride || !GAME.free) return null; let b = null, bd = 1.6; const t = (o, k) => { if (!o.on || o.robbed || o.down > 0 || o.dead) return; const d = Math.hypot(o.x - F.x, o.z - F.z); if (d < bd) { bd = d; b = { o, k, down: false }; } }, t2 = (o, k) => { if (!o.on || o.searched || !(o.down > 0 || o.dead)) return; let d = Math.hypot(o.x - F.x, o.z - F.z); if (o.m && o.m.bones) { const v = L.tv || (L.tv = new T3.Vector3()); o.m.bones[2].getWorldPosition(v); d = Math.min(d, Math.hypot(v.x - F.x, v.z - F.z)); } d -= 1; if (d < bd) { bd = d; b = { o, k, down: true }; } };   /* une victime à terre passe avant un passant debout ; on mesure aussi jusqu'au buste */
    if (F.ry > 0) return null; if (F.in) for (const f of G.inside.folk) { t(f, 'ped'); t2(f, 'ped'); } else { for (const p of G.traffic.peds) { t(p, 'ped'); t2(p, 'ped'); } for (const r of F.m2) { t(r, 'run'); t2(r, 'run'); } for (const q of G.bikes.list) t2(q, 'ped'); }
    for (const c of G.police.cars) if (c.on && c.dead && c.of.on && !c.of.in === !F.in) t2(c.of, 'cop'); return b;
  };
  L.rob = () => {
    const F = G.foot; if (!F.on || F.ride || F.busy > 0 || F.down > 0 || GAME.state !== 'play') return; if (!GAME.free) return UI.toast('Seulement en balade', '', 1.4); const b = L.near(), lt = F.in && G.inside.lootNear(F.x, F.z); if (lt && (!b || lt.d < Math.hypot(b.o.x - F.x, b.o.z - F.z))) return L.loot(lt); if (!b) return UI.toast('Personne à voler ici', 'Approchez-vous d’un passant', 1.5);
    const { o, k, down } = b; if (down) o.searched = 1; else o.robbed = 1; F.h = F.yaw = Math.atan2(o.z - F.z, o.x - F.x); F.vx = 0;
    /* à terre : on s'accroupit et on fouille les poches avant de trouver quelque chose ; debout : on arrache d'un geste */
    /* on s'approche tout contre la victime avant le geste */ const d = Math.hypot(o.x - F.x, o.z - F.z) || 1, gap = down ? .72 : .62, T = down ? 3.2 : 1.35; let to = [o.x - (o.x - F.x) / d * gap, o.z - (o.z - F.z) / d * gap], at = null;
    if (down && o.m && o.m.bones) { /* à genoux à côté du buste de la victime, pas à ses pieds */ const v = new T3.Vector3(); o.m.g.updateMatrixWorld(true); o.m.bones[2].getWorldPosition(v); const ax = v.x - o.x, az = v.z - o.z, l = Math.hypot(ax, az) || 1, px = -az / l, pz = ax / l, sd = (F.x - v.x) * px + (F.z - v.z) * pz >= 0 ? 1 : -1; to = [v.x + px * sd * .62, v.z + pz * sd * .62]; at = [v.x, v.z]; }
    F.robA = { t: 0, T, down, b, from: [F.x, F.z], to, look: at, took: false, at: down ? .7 : .52 }; F.busy = T; if (!down) { o.stun = Math.max(o.stun || 0, T * .55 + .1); o.vx = 0; } G.audio.step(2); };
  /* frigo d'un logement (de quoi manger ou boire en partant) ; caisse d'un commerce (la recette du jour) */
  const FRIDGE = ['Bière blonde', 'Jus d’orange', 'Coca', 'Sandwich jambon-beurre', 'Part de tarte', 'Pizza froide', 'Cidre brut', 'Salade de riz'];
  L.loot = lt => { const F = G.foot, I = G.inside, fr = lt.it.k === 'frigo', T = fr ? 2.4 : 1.9; I.looted.add(I.room.key + ':' + lt.i); F.h = F.yaw = Math.atan2(lt.z - F.z, lt.x - F.x); F.vx = 0; const d = Math.hypot(lt.x - F.x, lt.z - F.z) || 1, gap = fr ? .78 : .72, to = d > gap ? [lt.x - (lt.x - F.x) / d * gap, lt.z - (lt.z - F.z) / d * gap] : [F.x, F.z];
    F.robA = { t: 0, T, down: false, b: { o: { x: lt.x, z: lt.z }, loot: lt }, from: [F.x, F.z], to, look: [lt.x, lt.z], took: false, at: fr ? .45 : .5, box: fr ? 'frigo' : 'caisse' }; F.busy = T; G.audio.step(2); if (fr) G.audio.blip(90, .25, .06, 'sine'); else G.audio.blip(1800, .05, .1, 'square'); };
  L.takeLoot = b => { const F = G.foot, it = b.loot.it, kind = G.inside.room.d.kind; I0(); if (it.k === 'caisse') { const big = ['bijoux', 'tech', 'cave', 'pharmacie', 'epicerie'].includes(kind); let n = Math.round((big ? 120 + R() * 380 : 40 + R() * 180) * 2) / 2; L.add(n, 'Caisse vidée'); G.people.hold(F.m, 'portefeuille'); G.police.offence('caisse', 'Vol dans la caisse', 1, 2); }
    else { const n = FRIDGE[R() * FRIDGE.length | 0]; UI.toast('Vous fouillez le frigo', n, 1.6); G.police.offence('frigo', 'Vol chez l’habitant', .6, 1); F.robA.after = () => L.serve({ n, p: 4, heal: 12, mode: 'take', dr: DRINKS.includes(L.kind(n)) }); }
    G.inside.hit(); for (const f of G.inside.folk) if (f.on && !f.dead && !(f.down > 0) && Math.hypot(f.x - F.x, f.z - F.z) < 14) { if (f.fight) L.provoke(f); else f.flee = 9; } };
  const I0 = () => { };
  L.take = b => { if (b.loot) return L.takeLoot(b); const F = G.foot, { o, k, down } = b;
    let n = k === 'cop' ? 40 + R() * 80 : down ? 8 + R() * 60 : 4 + R() * 36; n = Math.round(n * 2) / 2;
    if (!down && R() < .12) n = 0; L.add(n, n ? down ? (k === 'cop' ? 'Portefeuille du policier' : 'Portefeuille fouillé') : 'Vol à l’arraché' : 'Poches vides !');
    if (n) G.people.hold(F.m, 'portefeuille'); if (!down) { G.people.react(o.m, o.x - F.x, o.z - F.z, 1); if (o.fight) L.provoke(o); else o.flee = 9; o.stun = .6; }
    if (F.in) G.inside.hit(); G.police.offence(k === 'cop' ? 'volc' : 'volp', down ? 'Vol sur une victime' : 'Vol à l’arraché', .6, k === 'cop' ? 2 : 1);
  };
  /* ---- passants qui se défendent ---- */
  L.provoke = o => { if (o.dead || !o.fight || o.att === 1) return; o.att = 1; o.flee = 0; o.cd = .25; o.pt = 0; o.v = o.v || 0; if (o.h === undefined) o.h = 0; UI.toast('Il se défend !', 'Frappez (E) ou fuyez', 1.6); };
  L.brawl = (p, dt) => {
    const F = G.foot, Q = G.people, me = F.me; F.shove(p, dt); if (p.stun > 0) p.stun -= dt;
    if (p.dead || p.down > 0) { if (!p.dead) { p.down -= dt; } Q.pose(p.m, p.x, p.z, p.h, 0, dt, { down: true }); return; }
    const dx = me.x - p.x, dz = me.z - p.z, d = Math.hypot(dx, dz), a = Math.atan2(dz, dx), fight = p.att === 1 && F.on && !F.in && !F.ride && GAME.state === 'play' && d < 45;
    let v = 0, u; if (p.att === 1 && !fight) p.att = 2;
    if (p.att === 2) { /* l'affaire est finie : il s'éloigne puis disparaît */ p.h += wrapA(a + Math.PI - p.h) * Math.min(1, dt * 4); v = 2.6; if (d > 70) { p.on = false; Q.show(p.m, false); return; } }
    else if (!(p.stun > 0)) {
      p.h += wrapA(a - p.h) * Math.min(1, dt * 9); if (p.pt > 0) { p.pt -= dt; u = 1 - Math.max(0, p.pt) / p.pT; if (!p.done && u >= Q.HIT) { p.done = true; if (d < 1.45 && F.down <= 0 && !(F.ry > 1.2 || F.clm)) L.hitMe(p, dx / (d || 1), dz / (d || 1)); } }
      else if (d < 1.15) { p.cd -= dt; if (p.cd <= 0 && F.down <= 0) { p.kind = R() * 3 | 0; p.pT = p.pt = Q.KIND[p.kind].T * 1.35; p.done = false; p.cd = .55 + R() * .6; G.audio.whoosh(); } }
      v = d > 1.05 ? (d > 3.5 ? 5.4 : 2.6) : 0; if (p.pt > 0) v = Math.min(v, 1.5);
    }
    if (v) { const ox = p.x, oz = p.z; F.go(p, Math.cos(p.h) * v * dt, Math.sin(p.h) * v * dt, .28); if (Math.hypot(p.x - ox, p.z - oz) < v * dt * .3) F.go(p, -Math.sin(p.h) * 2 * dt, Math.cos(p.h) * 2 * dt, .28); }
    Q.pose(p.m, p.x, p.z, p.h, v, dt, { hit: u, kind: p.kind, guard: p.att === 1 && d < 3.5 });
  };
  /* un passant vous touche ; un gros coup peut vous faire tomber */
  L.hitMe = (p, nx, nz) => { const F = G.foot, K = G.people.KIND[p.kind]; G.audio.thump(K.d); G.people.react(F.m, nx, nz, p.kind % 2 ? 1 : -1); F.kx = nx * 1.6; F.kz = nz * 1.6; F.shake = .1; for (let i = 0; i < 4; i++) G.damage.puff(F.x - nx * .12, 1.55, F.z - nz * .12, (R() - .5) * 1.6, R() * 1.2, (R() - .5) * 1.6, .32, .05, .22, 0xe9dccb, .5); F.hurt(4 + K.d * 3, 'Mis K.-O. par un passant'); if (R() < .14 && F.hp > 0) { F.down = 1.7; F.pt = 0; F.m.back = 1; } };
  /* ---- repas ---- */
  const D = {
    crepe: ['Crêperie', [['Galette complète', 9.5], ['Galette saucisse', 6.5], ['Galette chèvre-miel', 10], ['Crêpe beurre-sucre', 4], ['Crêpe caramel au beurre salé', 5.5], ['Bolée de cidre', 3.5]]],
    pizza: ['Pizzeria', [['Pizza margherita', 10.5], ['Pizza reine', 12], ['Pizza 4 fromages', 13], ['Calzone', 13.5], ['Tiramisu', 6], ['Soda', 3]]],
    italian: ['Cuisine italienne', [['Pâtes carbonara', 13.5], ['Lasagnes maison', 14], ['Risotto aux cèpes', 16], ['Pizza margherita', 11], ['Tiramisu', 6.5], ['Verre de chianti', 5]]],
    burger: ['Burgers', [['Burger classique', 9.5], ['Cheeseburger', 8], ['Burger bacon', 11], ['Frites', 3.5], ['Milkshake', 4.5], ['Soda', 3]]],
    kebab: ['Kebab', [['Kebab frites', 8], ['Assiette kebab', 11], ['Dürüm', 8.5], ['Frites', 3], ['Ayran', 2.5], ['Soda', 2.5]]],
    tacos: ['Tacos', [['French tacos M', 8.5], ['French tacos XL', 12], ['Nachos', 5], ['Frites', 3], ['Soda', 2.5]]],
    mexican: ['Cuisine mexicaine', [['Burrito', 11], ['Tacos al pastor', 10], ['Quesadilla', 9], ['Nachos', 6], ['Limonade', 3.5]]],
    japanese: ['Cuisine japonaise', [['Plateau de sushis', 17], ['Makis saumon', 7], ['Ramen', 13.5], ['Gyozas', 6], ['Chirashi', 15], ['Thé vert', 3]]],
    ramen: ['Ramen', [['Ramen tonkotsu', 14], ['Ramen miso', 13], ['Gyozas', 6], ['Karaage', 7], ['Thé vert', 3]]],
    poke: ['Poke', [['Poke saumon', 12.5], ['Poke poulet', 11.5], ['Poke végé', 10.5], ['Mochi', 3.5], ['Thé glacé', 3.5]]],
    vietnamese: ['Cuisine vietnamienne', [['Phở au bœuf', 12.5], ['Bo bun', 12], ['Nems', 6], ['Banh mi', 7], ['Thé au jasmin', 3]]],
    thai: ['Cuisine thaïe', [['Pad thaï', 13], ['Curry vert', 14], ['Soupe tom yam', 9], ['Riz gluant mangue', 6], ['Thé glacé', 3.5]]],
    chinese: ['Cuisine chinoise', [['Canard laqué', 15], ['Riz cantonais', 9], ['Raviolis vapeur', 7], ['Porc aigre-doux', 12], ['Thé au jasmin', 3]]],
    korean: ['Cuisine coréenne', [['Bibimbap', 14], ['Poulet frit coréen', 13], ['Kimchi', 4], ['Tteokbokki', 9], ['Thé d’orge', 3]]],
    asian: ['Cuisine asiatique', [['Bo bun', 12], ['Nems', 6], ['Poulet au curry', 11.5], ['Riz cantonais', 8.5], ['Thé au jasmin', 3]]],
    indian: ['Cuisine indienne', [['Poulet tikka masala', 14], ['Biryani', 13], ['Naan au fromage', 4], ['Samoussas', 5], ['Lassi', 4]]],
    lebanese: ['Cuisine libanaise', [['Assiette falafels', 11], ['Chawarma', 9], ['Houmous et pain pita', 6], ['Taboulé', 5.5], ['Baklava', 3.5]]],
    moroccan: ['Cuisine marocaine', [['Couscous royal', 16], ['Tajine d’agneau', 15], ['Pastilla', 12], ['Thé à la menthe', 3]]],
    turkish: ['Cuisine turque', [['Kebab assiette', 11], ['Lahmacun', 6], ['Pide', 9], ['Baklava', 3.5], ['Ayran', 2.5]]],
    greek: ['Cuisine grecque', [['Gyros', 10], ['Moussaka', 14], ['Salade grecque', 9], ['Tzatziki', 5], ['Baklava', 3.5]]],
    african: ['Cuisine africaine', [['Mafé', 13], ['Poulet yassa', 13], ['Alloco', 5], ['Thiéboudienne', 14], ['Bissap', 3]]],
    seafood: ['Fruits de mer', [['Moules-frites', 15], ['Douzaine d’huîtres', 19], ['Sandre au beurre blanc', 21], ['Fish and chips', 13], ['Verre de muscadet', 4.5]]],
    chicken: ['Poulet frit', [['Seau de poulet frit', 12], ['Tenders', 7.5], ['Wings', 7], ['Frites', 3], ['Soda', 3]]],
    sandwich: ['Sandwicherie', [['Jambon-beurre', 4.5], ['Sandwich poulet crudités', 6.5], ['Panini', 6], ['Salade', 7.5], ['Cookie', 2.5], ['Soda', 2.5]]],
    bagel: ['Bagels', [['Bagel saumon', 9], ['Bagel pastrami', 9.5], ['Cheesecake', 5], ['Café', 2.5]]],
    salad: ['Salades', [['Salade César', 11], ['Bowl quinoa', 11.5], ['Soupe du jour', 6], ['Jus pressé', 4.5]]],
    glace: ['Glacier', [['Glace 2 boules', 4.5], ['Glace 3 boules', 6], ['Sundae caramel', 6.5], ['Gaufre chantilly', 5]]],
    cafe: ['Café', [['Café', 2], ['Cappuccino', 3.8], ['Chocolat chaud', 3.5], ['Croissant', 1.5], ['Part de gâteau', 4.5], ['Jus d’orange', 4]]],
    bar: ['Bar', [['Demi pression', 3.5], ['Verre de muscadet', 4], ['Café', 2], ['Croque-monsieur', 7.5], ['Planche mixte', 14], ['Soda', 3.5]]],
    french: ['Cuisine française', [['Plat du jour', 14.5], ['Entrecôte frites', 19], ['Sandre au beurre blanc', 21], ['Croque-monsieur salade', 11], ['Café gourmand', 7.5], ['Verre de muscadet', 4.5]]],
    boulangerie: ['Boulangerie', [['Baguette tradition', 1.3], ['Croissant', 1.2], ['Pain au chocolat', 1.3], ['Sandwich jambon-beurre', 4.5], ['Flan pâtissier', 3], ['Gâteau nantais', 4]]],
    fastfood: ['Restauration rapide', [['Menu burger', 10], ['Wrap poulet', 6], ['Frites', 3], ['Nuggets', 5], ['Soda', 3]]],
  };
  const ALIAS = { sushi: 'japanese', pasta: 'italian', vietnamese: 'vietnamese', cambodian: 'asian', taiwanese: 'asian', indonesian: 'asian', syrian: 'lebanese', arab: 'lebanese', egyptian: 'lebanese', armenian: 'lebanese', afghan: 'turkish', mediterranean: 'greek', couscous: 'moroccan', fish: 'seafood', fish_and_chips: 'seafood', french_tacos: 'tacos', hot_dog: 'burger', fried_chicken: 'chicken', ice_cream: 'glace', frozen_yogurt: 'glace', waffle: 'glace', coffee_shop: 'cafe', coffe_shop: 'cafe', bubble_tea: 'cafe', cake: 'cafe', brunch: 'cafe', deli: 'sandwich', snack: 'sandwich', pita: 'kebab', naan: 'indian', bistro: 'french', brasserie: 'french', regional: 'french', breton: 'crepe', alsatian: 'french', corsican: 'french', steak: 'french', cheese: 'french', international: 'french', fries: 'burger', potato: 'french', poutine: 'burger', cordon_bleu: 'french', pie: 'cafe', belgian: 'french', british: 'burger', caribbean: 'african', brazilian: 'mexican', argentinian: 'french', empanada: 'mexican', spanish: 'greek', tapas: 'greek', portuguese: 'french', scandinavian: 'french' };
  const WORDS = [[/cr[eê]p|galette|bigoud/i, 'crepe'], [/pizz/i, 'pizza'], [/sushi|japon|tokyo|osaka|maki/i, 'japanese'], [/ramen/i, 'ramen'], [/pok[eé]/i, 'poke'], [/burger|mc ?do|quick|five guys/i, 'burger'], [/k[eé]bab|d[oöe]ner|istanbul|anatoli/i, 'kebab'], [/tacos/i, 'tacos'], [/kfc|chicken|poulet/i, 'chicken'], [/subway|sandwich|bagel/i, 'sandwich'], [/starbucks|coffee|caf[eé]\b|torr[eé]f/i, 'cafe'], [/glac|gelat|ice/i, 'glace'], [/tha[iï]|bangkok/i, 'thai'], [/ph[oở]\b|viet|saigon|hano[iï]/i, 'vietnamese'], [/wok|chin|p[eé]kin|asia/i, 'asian'], [/tandoori|india|curry|ma?harajah?/i, 'indian'], [/tratt|ital|ristor|pasta/i, 'italian'], [/hu[iî]tre|oyster|moule|crabe|poisson|fish/i, 'seafood'], [/liban|falafel|beyrouth/i, 'lebanese'], [/pub|bar\b|bi[eè]re|brasserie/i, 'bar']];
  const EAT = ['resto', 'fastfood', 'bar', 'boulangerie'];
  /* carte du lieu : cuisine OpenStreetMap, sinon le nom, sinon la nature du lieu */
  L.carte = d => { const c = (window.NANTES_CUISINE || {})[d.n]; let k = null; if (c) for (const q of c.split(';').map(s => s.trim().toLowerCase())) { const a = D[q] ? q : ALIAS[q]; if (a) { k = a; break; } } if (!k && d.kind !== 'boulangerie') for (const [re, q] of WORDS) if (re.test(d.n || '')) { k = q; break; } if (!k) k = d.kind === 'resto' ? 'french' : d.kind; return D[k] || D.french; };
  /* lieu où l'on peut commander : la salle où l'on est, ou la porte du restaurant devant laquelle on se tient (à emporter) */
  L.spot = () => { const F = G.foot, I = G.inside; if (!GAME.free || !F.on || F.ride || F.ry > 0) return null; if (F.in) return I.room && EAT.includes(I.room.d.kind) ? I.room.d : null; const d = G.shops.near(F.x, F.z, 3); return d && EAT.includes(d.kind) ? d : null; };
  L.canEat = () => !!L.spot();
  L.food = () => { if (L.menu) return L.close(); const d = L.spot(); if (!d) return UI.toast('Pas de restaurant ici', 'Entrez dans un restaurant, un bar, un fast-food ou une boulangerie, ou placez-vous devant sa porte', 2.2); const [t, items] = L.carte(d); L.menu = { n: d.n || 'Restaurant', t, items }; L.draw(); G.audio.blip(660, .06, .08, 'sine'); };
  L.close = () => { L.menu = null; const e = document.querySelector('#food'); if (e) e.hidden = true; };
  /* ---- plats en 3D : nature du plat d'après son nom, présentation sur place (assiette, verre) ou à emporter (emballage) ---- */
  const KINDS = [[/bière|pinte|demi|ipa|blonde|ambrée|stout|pression/i, 'beer'], [/vin|muscadet|gros-plant|champagne|rosé|kir|spritz|cocktail|mojito/i, 'wine'], [/cidre|bolée|poiré/i, 'cider'], [/café|expresso|espresso|cappuccino|latte|thé|chocolat chaud|noisette|capuccino|infusion/i, 'coffee'], [/coca|soda|jus|limonade|sirop|\beau\b|orangina|smoothie|milk|frappé|ice tea|thé glacé/i, 'soda'],
    [/entrecôte|steak|bavette|magret|confit|poulet|filet|côte de|andouillette|sandre|poisson|moules|plat du jour/i, 'plate'], [/glace|sorbet|coupe|sundae|cornet/i, 'ice'], [/galette|crêpe|crepe/i, 'crepe'], [/pizza|margherita|regina|calzone|4 fromages|napolitaine/i, 'pizza'], [/burger|cheese|big|whopper/i, 'burger'], [/frites|nuggets|wings|tenders|potatoes/i, 'fries'], [/sushi|maki|sashimi|california|chirashi|temaki|nigiri|poke|poké/i, 'sushi'],
    [/ramen|ph[oở]|soupe|bouillon|bo bun|nouilles|pad thaï|pad thai|udon|wok|curry|riz/i, 'bowl'], [/pâtes|spaghetti|tagliatelle|lasagne|risotto|carbonara|bolognaise|gnocchi|penne|ravioli/i, 'pasta'], [/kebab|tacos|wrap|sandwich|panini|baguette|jambon|croque|bagel|hot.?dog|falafel|durum|club/i, 'sandwich'],
    [/croissant|pain au chocolat|chocolatine|brioche|chausson|éclair|tarte|gâteau|flan|macaron|cookie|muffin|beignet|dessert|fondant|mousse|crème brûlée|tiramisu|kouign|far|paris-brest|cannelé|financier|madeleine|pain|viennoiserie/i, 'pastry'], [/salade|bowl/i, 'salad']];
  L.kind = n => { for (const [re, k] of KINDS) if (re.test(n)) return k; return 'plate'; };
  const MC = {}, mat = (c, o = {}) => { const k = c + JSON.stringify(o); return MC[k] || (MC[k] = new T3.MeshStandardMaterial(Object.assign({ color: c, roughness: .6 }, o))); };
  const add = (g, geo, c, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, o) => { const m = new T3.Mesh(geo, mat(c, o)); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = true; g.add(m); return m; };
  const CY = (a, b, h, n = 24) => new T3.CylinderGeometry(a, b, h, n), BX = (a, b, c) => new T3.BoxGeometry(a, b, c), SP = (r, sy = 1) => new T3.SphereGeometry(r, 16, 10).scale(1, sy, 1);
  const GLASS = { transparent: true, opacity: .35, roughness: .05, metalness: .1 };
  /* contenu comestible, centré, posé à y = 0 (il rétrécit à chaque bouchée) */
  function food(k, take) { const f = new T3.Group(), r = Math.random;
    if (k === 'crepe') { add(f, BX(.16, .008, .16), 0xb5763a, 0, .004, 0); if (!take) { add(f, CY(.03, .03, .01, 16), 0xf4f0e2, 0, .012, 0); add(f, CY(.014, .014, .012, 12), 0xf2a51a, 0, .016, 0); add(f, BX(.05, .006, .03), 0xd99b8a, .04, .011, -.03); } }
    else if (k === 'pizza') { add(f, CY(take ? .08 : .14, take ? .08 : .14, .012, 32), 0xd9a55a, 0, .006, 0); add(f, CY(take ? .072 : .128, take ? .072 : .128, .006, 32), 0xc8401f, 0, .013, 0); for (let q = 0; q < 9; q++) add(f, CY(.012, .012, .006, 10), r() < .5 ? 0xf0dca0 : 0x7a2a22, (r() - .5) * .16, .017, (r() - .5) * .16); }
    else if (k === 'burger') { add(f, SP(.055, .45), 0xc98a3c, 0, .045, 0); add(f, CY(.057, .057, .014, 20), 0x4a2a18, 0, .022, 0); add(f, CY(.06, .06, .005, 20), 0x6da83a, 0, .031, 0); add(f, CY(.056, .053, .02, 20), 0xd9a05a, 0, .01, 0); }
    else if (k === 'fries') { for (let q = 0; q < 14; q++) add(f, BX(.008, .07, .008), 0xf0c050, (r() - .5) * .05, .05, (r() - .5) * .035, (r() - .5) * .4, 0, (r() - .5) * .4); }
    else if (k === 'sushi') { for (let q = 0; q < 6; q++) { const m = add(f, CY(.018, .018, .022, 14), 0x1e2a1a, -.05 + (q % 3) * .05, .011, (q < 3 ? -.025 : .025)); add(f, CY(.013, .013, .023, 12), 0xf5f2ea, m.position.x, .012, m.position.z); add(f, CY(.006, .006, .024, 8), q % 2 ? 0xf07a5a : 0x4f9a5a, m.position.x, .013, m.position.z); } }
    else if (k === 'bowl') { add(f, CY(.075, .07, .01, 24), 0xc9883a, 0, .045, 0); for (let q = 0; q < 6; q++) add(f, BX(.03, .006, .006), 0xf1e2b0, (r() - .5) * .08, .051, (r() - .5) * .08, 0, r() * 3, 0); add(f, SP(.014), 0xf5f2e8, .03, .053, .02); add(f, BX(.02, .004, .02), 0x3b8a3a, -.025, .052, -.02); }
    else if (k === 'pasta') { add(f, SP(.07, .4), 0xe8c766, 0, .02, 0); add(f, SP(.035, .4), 0xb83a22, 0, .035, 0); add(f, BX(.012, .004, .012), 0x3a8a3a, .01, .047, 0); }
    else if (k === 'sandwich') { add(f, CY(.03, .03, .2, 14), 0xd8a560, 0, .03, 0, 0, 0, Math.PI / 2); add(f, BX(.17, .012, .04), 0x8a3a2a, 0, .035, .012); add(f, BX(.16, .006, .045), 0x6da83a, 0, .045, .01); }
    else if (k === 'pastry') { add(f, SP(.045, .55), 0xd08a3a, 0, .022, 0); add(f, SP(.035, .5), 0xc27a30, .035, .02, 0); add(f, SP(.035, .5), 0xc27a30, -.035, .02, 0); }
    else if (k === 'ice') { for (let q = 0; q < 3; q++) add(f, SP(.028), [0xf3d7e1, 0xf1e6c0, 0x6a3a22][q], (q - 1) * .025, .03 + (q === 1 ? .02 : 0), 0); }
    else if (k === 'salad') { for (let q = 0; q < 12; q++) add(f, BX(.035, .004, .03), r() < .7 ? 0x5aa03a : 0xd8402a, (r() - .5) * .14, .01 + r() * .03, (r() - .5) * .14, r(), r() * 3, r()); add(f, SP(.02), 0xf2efe0, .03, .02, .02); }
    else { add(f, BX(.09, .022, .06), 0x6a2f1e, -.02, .011, 0); for (let q = 0; q < 8; q++) add(f, BX(.008, .008, .06), 0xf0c050, .06, .006 + (q % 2) * .008, (q - 4) * .009, 0, (r() - .5) * .5, 0); add(f, SP(.018), 0x3f8a3a, .0, .015, .05); add(f, SP(.012), 0xd8402a, -.05, .012, .045); }
    return f; }
  /* boissons : récipient et liquide (le liquide baisse à chaque gorgée) */
  function drink(k, take) { const g = new T3.Group(), f = new T3.Group();
    if (take) { add(g, CY(.04, .03, .13, 20), k === 'coffee' ? 0xf4efe6 : 0xd8221e, 0, .065, 0); add(g, CY(.042, .042, .012, 20), 0xf4f4f4, 0, .135, 0); if (k !== 'coffee') add(g, CY(.004, .004, .1, 6), 0xffffff, .012, .17, 0, 0, 0, .15); return { g, f }; }
    const L2 = { beer: [.035, .03, .16, 0xe2a42a], wine: [.035, .022, .07, 0x6a0d1d], cider: [.05, .045, .08, 0xe8b54a], coffee: [.035, .03, .06, 0x3b2314], soda: [.035, .03, .13, 0x3a1a10] }[k] || [.035, .03, .12, 0xe2a42a];
    if (k === 'wine') { add(g, CY(.04, .02, .09, 20), 0xdfe9ec, 0, .14, 0, 0, 0, 0, GLASS); add(g, CY(.004, .004, .09, 8), 0xdfe9ec, 0, .05, 0, 0, 0, 0, GLASS); add(g, CY(.03, .03, .004, 16), 0xdfe9ec, 0, .002, 0, 0, 0, 0, GLASS); f.position.y = .1; }
    else if (k === 'coffee' || k === 'cider') { add(g, CY(.065, .055, .008, 24), 0xf4f2ec, 0, .004, 0); add(g, CY(L2[0] + .004, L2[1] + .004, L2[2], 20), k === 'cider' ? 0xe9e2d0 : 0xf4f2ec, 0, .008 + L2[2] / 2, 0); f.position.y = .008; }
    else { add(g, CY(L2[0], L2[1], L2[2], 20), 0xdfe9ec, 0, L2[2] / 2, 0, 0, 0, 0, GLASS); }
    add(f, CY(L2[0] - .004, L2[1] - .003, L2[2] * .8, 18), L2[3], 0, L2[2] * .42, 0); if (k === 'beer') add(f, CY(L2[0] - .003, L2[0] - .004, .02, 18), 0xfaf6ea, 0, L2[2] * .85, 0); g.add(f); return { g, f }; }
  const DRINKS = ['beer', 'wine', 'cider', 'coffee', 'soda'];
  /* sur place : assiette et couverts sur la table ; à emporter : emballage tenu en main */
  L.dish = (n, take) => { const k = L.kind(n); if (DRINKS.includes(k)) { const d = drink(k, take); return { k, g: d.g, f: d.f, dr: true }; } const g = new T3.Group(), f = food(k, take);
    if (take) { const pack = { sandwich: [BX(.2, .07, .07), 0xf2ead8], burger: [BX(.12, .07, .12), 0xf2ead8], fries: [CY(.04, .03, .08, 4), 0xd8221e], pizza: [BX(.17, .01, .14), 0xd8c49a], crepe: [CY(.045, .01, .12, 16), 0xf2ead8], sushi: [BX(.18, .03, .1), 0x1a1a1a], bowl: [CY(.075, .06, .07, 20), 0xf2ead8], pastry: [BX(.12, .1, .06), 0xe8dcc0], ice: [CY(.03, .004, .1, 14), 0xc9924e], salad: [CY(.075, .065, .05, 20), 0xf4f4f4] }[k] || [BX(.16, .05, .1), 0xd8c49a];
      const p = add(g, pack[0], pack[1], 0, 0, 0); if (k === 'ice' || k === 'crepe') { p.position.y = -.05; f.position.y = -.02; } else if (k === 'sandwich' || k === 'burger') { p.scale.set(.6, 1, 1); p.position.x = -.04; f.position.set(.02, -.02, -.035); } else f.position.y = .02; g.add(f); return { k, g, f }; }
    add(g, CY(.135, .11, .014, 32), 0xf7f6f2, 0, .007, 0); add(g, CY(.1, .1, .002, 32), 0xffffff, 0, .015, 0); f.position.y = .016; g.add(f);
    add(g, BX(.008, .003, .17), 0xc8cccf, .17, .002, 0, 0, 0, 0, { metalness: .9, roughness: .25 }); add(g, BX(.008, .003, .2), 0xc8cccf, -.17, .002, 0, 0, 0, 0, { metalness: .9, roughness: .25 }); add(g, CY(.03, .028, .08, 16), 0xdfe9ec, .14, .04, -.14, 0, 0, 0, GLASS); return { k, g, f }; };
  /* commande : on choisit le plat, puis sur place ou à emporter */
  L.order = i => { const m = L.menu; if (!m) return; if (m.sel === undefined) { if (!m.items[i]) return; const p = m.items[i][1]; if (SAVE.money < p) { UI.toast('Pas assez d’argent', `Il vous manque ${eur(p - SAVE.money)}`, 1.8); return G.audio.blip(160, .15, .15, 'square'); } m.sel = i; return L.draw(); } if (i > 1) return; L.buy(m.sel, i === 0 ? 'place' : 'take'); };
  L.buy = (i, mode) => { const m = L.menu, [n, p] = m.items[i], F = G.foot, d = L.spot(); L.add(-p, n); const heal = clamp(Math.round(p * 3.2), 4, 60); L.close(); const meal = { n, p, heal, mode, dr: DRINKS.includes(L.kind(n)) }; G.audio.blip(520, .1, .1, 'sine');
    if (mode === 'take') return L.serve(meal);
    if (!F.in && d) { G.inside.enter(d); F.pend = { meal, t: 1 }; return; } L.sitDown(meal); };
  /* sur place : on va jusqu'à une chaise libre, on s'assoit, l'assiette arrive */
  L.sitDown = meal => { const F = G.foot, st = F.in && G.inside.seat(F.x, F.z); if (!st) { UI.toast('Plus de table libre', 'Vous mangez debout', 1.6); return L.serve(Object.assign(meal, { mode: 'stand' })); } F.walkTo = { x: st.x, z: st.z, h: st.h, t: 0, meal }; UI.toast('Installez-vous', meal.n, 1.4); };
  L.serve = meal => { const F = G.foot, take = meal.mode !== 'place', D = L.dish(meal.n, take), T = take ? clamp(5 + meal.p * .25, 6, 10) : clamp(8 + meal.p * .4, 10, 16);
    F.eat = { t: 0, T, heal: meal.heal, n: meal.n, dr: D.dr, mode: meal.mode, f: D.f, s0: 1, walk: meal.mode === 'take' }; if (!F.eat.walk) { F.busy = T; F.vx = 0; }
    if (meal.mode === 'place' && F.seat) { /* l'assiette est posée devant soi, on mange à la fourchette (ou on boit son verre) */ const c = Math.cos(F.h), s = Math.sin(F.h); if (D.dr) { G.people.hold(F.m, D.g); } else { D.g.position.set(F.x + c * .42, .762, F.z + s * .42); D.g.rotation.y = -F.h; G.inside.prop(D.g); F.eat.plate = D.g; const fk = new T3.Group(); add(fk, BX(.006, .004, .17), 0xc8cccf, 0, 0, 0, 0, 0, 0, { metalness: .9, roughness: .25 }); fk.userData.bite = add(fk, SP(.012), D.f.children[0] ? D.f.children[0].material.color.getHex() : 0xc98a3c, 0, .006, .075); G.people.hold(F.m, fk); F.eat.fork = fk; } }
    else G.people.hold(F.m, D.g);
    UI.toast('Bon appétit !', meal.n + (meal.mode === 'take' ? ' · à emporter' : ''), 1.6); };
  L.ate = e => { const F = G.foot; F.hp = Math.min(100, F.hp + e.heal); G.people.hold(F.m, null); UI.toast('Miam !', `${e.n} · +${e.heal} de vie`, 2); G.audio.blip(880, .08, .1, 'sine'); };
  L.draw = () => { const m = L.menu, e = document.querySelector('#food'); if (!m || !e) return; e.hidden = false; if (m.sel !== undefined) { const [n, p] = m.items[m.sel]; e.innerHTML = `<h3>${n.replace(/</g, '&lt;')}</h3><small>${eur(p)}</small><ol><li data-i="0"><kbd>1</kbd><span>Sur place, à table</span></li><li data-i="1"><kbd>2</kbd><span>À emporter</span></li></ol><p><kbd>O</kbd> annuler</p>`; e.onclick = ev => { const li = ev.target.closest('li'); if (li) L.order(+li.dataset.i); }; return; } e.innerHTML = `<h3>${m.n.replace(/</g, '&lt;')}</h3><small>${m.t}</small><ol>${m.items.map(([n, p], i) => `<li data-i="${i}" class="${SAVE.money < p ? 'no' : ''}"><kbd>${i + 1}</kbd><span>${n}</span><b>${eur(p)}</b></li>`).join('')}</ol><p>Votre argent : <b>${eur(SAVE.money)}</b><br><kbd>1</kbd>…<kbd>${m.items.length}</kbd> commander (ou cliquez) · <kbd>O</kbd> fermer</p>`; e.onclick = ev => { const li = ev.target.closest('li'); if (li) L.order(+li.dataset.i); }; };
  L.update = dt => {
    if (L.gain) { L.gain.t -= dt; if (L.gain.t <= 0) L.gain = null; } if (L.menu && !L.canEat()) L.close(); const e = document.querySelector('#cash'); if (!e) return; const on = GAME.free && GAME.state !== 'menu', g = L.gain, P = G.police.on ? Math.round(G.police.pts) : -1, k = SAVE.money + '|' + P + '|' + (g ? g.n + g.why : ''); e.hidden = !on; if (e.dataset.k !== k) { e.dataset.k = k; e.innerHTML = `<b>${eur(SAVE.money)}</b>${P >= 0 ? `<em>${fmtP(P)}</em>` : ''}${g ? `<span class="${g.n < 0 ? 'm' : ''}">${g.n > 0 ? '+' : g.n < 0 ? '−' : ''}${g.n ? eur(Math.abs(g.n)) : ''} ${g.why}</span>` : ''}`; } };
  return L;
})();
