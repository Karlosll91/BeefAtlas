const fs = require('fs');
const src = fs.readFileSync('src/data_cuts.js', 'utf8');
const ctx = {};
new Function('ctx', src + '\nObject.assign(ctx,{COUNTRIES,METHODS,PROPS,PRICE,ZONES,CUTS});')(ctx);
const { COUNTRIES, METHODS, CUTS, ZONES } = ctx;
const ids = new Set(CUTS.map(c => c.id)); const errs = [];
if (ids.size !== CUTS.length) errs.push('dup cut ids');
for (const c of CUTS) {
  for (const k of COUNTRIES) if (!c.names[k.id] || !c.names[k.id][0]) errs.push('name missing ' + c.id + ' ' + k.id);
  for (const m in c.m) if (!METHODS[m]) errs.push('bad method ' + c.id + ' ' + m);
  for (const m in (c.why || {})) { if (!METHODS[m]) errs.push('bad why ' + c.id + ' ' + m); if (!c.m[m]) errs.push('why without m ' + c.id + ' ' + m); if (c.why[m].length !== 2) errs.push('why pair ' + c.id + m); }
  if (!ZONES[c.zone]) errs.push('zone ' + c.id);
  for (const f of ['d', 'tip', 'cook']) if (!c[f] || c[f].length !== 2 || !c[f][0] || !c[f][1]) errs.push('text ' + c.id + ' ' + f);
  for (const f of ['t', 'f', 'c', 'v', 'price']) if (!(c[f] >= 1 && c[f] <= 5)) errs.push('prop ' + c.id + ' ' + f);
  if (!c.muscle) errs.push('muscle ' + c.id);
  if (!Array.isArray(c.pieces) || !Array.isArray(c.reg)) errs.push('arr ' + c.id);
}
let n = 0; const seen = new Map(); const byCC = {}, byM = {}, byCut = {};
const CC = fs.readFileSync('src/app.js', 'utf8').match(/\('CO:Colombia[\s\S]*?INT:General\|General'\)/)[0];
const ccs = new Set([...CC.matchAll(/([A-Z]{2,3}):/g)].map(m => m[1]));
for (let i = 1; i <= 5; i++) for (const l of fs.readFileSync('src/dishes_' + i + '.txt', 'utf8').split('\n')) {
  if (!l.trim() || l[0] === '#') continue; n++;
  const f = l.split('|');
  if (f.length !== 7) { errs.push('fields(' + f.length + ') ' + l); continue; }
  if (!ccs.has(f[1])) errs.push('cc ' + l);
  if (!METHODS[f[2]]) errs.push('method ' + l);
  if (!ids.has(f[3])) errs.push('best ' + l);
  for (const a of (f[4] ? f[4].split(',') : [])) { if (!ids.has(a)) errs.push('alt ' + l); if (a === f[3]) errs.push('alt=best ' + l); }
  if (!f[5] || !f[6]) errs.push('gloss ' + l);
  const key = f[0].toLowerCase(); if (seen.has(key)) errs.push('dup dish ' + f[0]); seen.set(key, 1);
  byCC[f[1]] = (byCC[f[1]] || 0) + 1; byM[f[2]] = (byM[f[2]] || 0) + 1; byCut[f[3]] = (byCut[f[3]] || 0) + 1;
  const cut = CUTS.find(c => c.id === f[3]); if (!cut.m[f[2]]) errs.push('best cut lacks method: ' + f[0] + ' ' + f[3] + ' ' + f[2]);
}
console.log('dishes', n, 'cuts', CUTS.length, 'errors', errs.length);
console.log(errs.slice(0, 60).join('\n'));
console.log('by method', JSON.stringify(byM)); console.log('by cut', JSON.stringify(byCut));
console.log('cuisines', Object.keys(byCC).length, JSON.stringify(Object.entries(byCC).sort((a, b) => b[1] - a[1]).slice(0, 25)));

// ---- doneness, glossary, phrases and the Portuguese layer
{
  const x = {}, e2 = [];
  new Function('x', src + fs.readFileSync('src/data_extra.js', 'utf8') + fs.readFileSync('src/data_pt.js', 'utf8') + '\nObject.assign(x,{DONENESS,DONE_REC,PORTION,PHRASES,GLOSSARY,GLOSS_GROUPS,PT});')(x);
  const tri = (p, w) => { if (!Array.isArray(p) || p.length !== 3 || p.some((s) => typeof s !== 'string')) e2.push('triple ' + w); };
  for (const k of COUNTRIES) { const n = x.DONENESS.names[k.id]; if (!n || n.length !== x.DONENESS.levels.length || n.some((v) => !v[0])) e2.push('doneness names ' + k.id); if (!x.DONENESS.order[k.lang.slice(0, 2)]) e2.push('order phrase ' + k.lang); if (!x.PT.countries[k.id]) e2.push('pt country ' + k.id); }
  x.DONENESS.levels.forEach((l) => { tri(l.n, l.id); tri(l.d, l.id); });
  x.DONENESS.pitfalls.forEach((p, i) => { tri(p.t, 'pitfall' + i); tri(p.d, 'pitfall' + i); });
  for (const c of CUTS) {
    if (!x.DONE_REC[c.id]) e2.push('no doneness rule ' + c.id);
    const o = x.PT.cuts[c.id]; if (!o || !o.d || !o.tip || !o.cook) { e2.push('pt cut ' + c.id); continue; }
    for (const m in (c.why || {})) if (!(o.why || {})[m]) e2.push('pt why ' + c.id + ' ' + m);
  }
  for (const m in METHODS) { if (!x.PORTION.yield[m]) e2.push('yield ' + m); const o = x.PT.methods[m]; if (!o || !o.n || !o.v || !o.need || !o.ask) e2.push('pt method ' + m);
    for (const l of ['es', 'pt', 'en', 'fr', 'it']) if (!x.PHRASES.method[m] || !x.PHRASES.method[m][l] || !x.PHRASES.req[m][l]) e2.push('phrase ' + m + ' ' + l); }
  const gid = new Set();
  for (const g of x.GLOSSARY) { tri(g.t, g.id); tri(g.aka, g.id); tri(g.d, g.id); if (gid.has(g.id)) e2.push('dup term ' + g.id); gid.add(g.id); if (!x.GLOSS_GROUPS[g.g]) e2.push('group ' + g.id); if (g.cut && !ids.has(g.cut) && !/^[pa][a-z]{2}$/.test(g.cut)) e2.push('term cut ' + g.id); }
  console.log('extra: glossary', x.GLOSSARY.length, 'errors', e2.length); console.log(e2.join('\n'));
}

// ---- pork: cuts, names, dishes
{
  const x = {}, e3 = [];
  new Function('x', src + fs.readFileSync('src/data_extra.js', 'utf8') + fs.readFileSync('src/data_pork.js', 'utf8') + '\nObject.assign(x,{PORK,SPECIES,DONE_REC,CUTS,METHODS,ZONES});')(x);
  const pid = new Set(x.PORK.map((c) => c.id));
  if (pid.size !== x.PORK.length) e3.push('dup pork ids');
  for (const c of x.PORK) {
    if (ids.has(c.id)) e3.push('id clashes with beef ' + c.id);
    for (const k of COUNTRIES) if (!c.names[k.id] || !c.names[k.id][0]) e3.push('name missing ' + c.id + ' ' + k.id);
    for (const f of ['d', 'tip', 'cook']) if (!c[f] || c[f].length !== 3 || c[f].some((t) => !t)) e3.push('text ' + c.id + ' ' + f);
    for (const m in c.m) if (!x.METHODS[m]) e3.push('bad method ' + c.id + ' ' + m);
    for (const m in (c.why || {})) { if (!c.m[m]) e3.push('why without m ' + c.id + ' ' + m); if (c.why[m].length !== 3) e3.push('why triple ' + c.id + ' ' + m); }
    for (const f of ['t', 'f', 'c', 'v']) if (!(c[f] >= 1 && c[f] <= 5)) e3.push('prop ' + c.id + ' ' + f);
    if (!(c.price >= 1 && c.price <= 4)) e3.push('price ' + c.id);
    if (!x.ZONES[c.zone]) e3.push('zone ' + c.id);
    if (!x.DONE_REC[c.id]) e3.push('no doneness rule ' + c.id);
  }
  for (const k in x.SPECIES) { if (!x.CUTS.some((c) => c.id === x.SPECIES[k].first)) e3.push('species first ' + k); }
  let np = 0; const used = {};
  for (const l of fs.readFileSync('src/dishes_pork.txt', 'utf8').split('\n')) {
    if (!l.trim() || l[0] === '#') continue; np++;
    const f = l.split('|');
    if (f.length !== 7) { e3.push('fields(' + f.length + ') ' + l); continue; }
    if (!ccs.has(f[1])) e3.push('cc ' + l);
    if (!x.METHODS[f[2]]) e3.push('method ' + l);
    if (!pid.has(f[3])) e3.push('best ' + l);
    for (const a of (f[4] ? f[4].split(',') : [])) { if (!pid.has(a)) e3.push('alt ' + l); if (a === f[3]) e3.push('alt=best ' + l); }
    if (!f[5] || !f[6]) e3.push('gloss ' + l);
    const key = f[0].toLowerCase(); if (seen.has(key)) e3.push('dup dish ' + f[0]); seen.set(key, 1);
    used[f[3]] = (used[f[3]] || 0) + 1;
    const cut = x.PORK.find((c) => c.id === f[3]); if (cut && !cut.m[f[2]]) e3.push('best cut lacks method: ' + f[0] + ' ' + f[3] + ' ' + f[2]);
  }
  for (const c of x.PORK) if (!used[c.id]) e3.push('no dish for ' + c.id);
  for (const k in x.SPECIES) if (k === 'pork' && !fs.readFileSync('src/dishes_pork.txt', 'utf8').includes('\n' + x.SPECIES[k].dish + '|')) e3.push('species dish ' + k);
  console.log('pork: cuts', x.PORK.length, 'dishes', np, 'errors', e3.length); console.log(e3.join('\n'));
}

// ---- chicken: cuts, names, dishes
{
  const x = {}, e4 = [];
  new Function('x', src + fs.readFileSync('src/data_extra.js', 'utf8') + fs.readFileSync('src/data_pt.js', 'utf8') + fs.readFileSync('src/data_pork.js', 'utf8') + fs.readFileSync('src/data_chicken.js', 'utf8') + '\nObject.assign(x,{CHICKEN,SPECIES,DONE_REC,CUTS,METHODS,ZONES,PT});')(x);
  const cid = new Set(x.CHICKEN.map((c) => c.id));
  if (cid.size !== x.CHICKEN.length) e4.push('dup chicken ids');
  if (new Set(x.CUTS.map((c) => c.id)).size !== x.CUTS.length) e4.push('id clash across species');
  for (const c of x.CHICKEN) {
    for (const k of COUNTRIES) if (!c.names[k.id] || !c.names[k.id][0]) e4.push('name missing ' + c.id + ' ' + k.id);
    for (const f of ['d', 'tip', 'cook']) if (!c[f] || c[f].length !== 3 || c[f].some((t) => !t)) e4.push('text ' + c.id + ' ' + f);
    for (const m in c.m) if (!x.METHODS[m]) e4.push('bad method ' + c.id + ' ' + m);
    for (const m in (c.why || {})) { if (!c.m[m]) e4.push('why without m ' + c.id + ' ' + m); if (c.why[m].length !== 3) e4.push('why triple ' + c.id + ' ' + m); }
    for (const f of ['t', 'f', 'c', 'v']) if (!(c[f] >= 1 && c[f] <= 5)) e4.push('prop ' + c.id + ' ' + f);
    if (!(c.price >= 1 && c.price <= 4)) e4.push('price ' + c.id);
    if (!x.ZONES[c.zone] || !x.PT.zones[c.zone]) e4.push('zone ' + c.id);
    if (!x.DONE_REC[c.id]) e4.push('no doneness rule ' + c.id);
  }
  if (!x.SPECIES.chicken || !x.CUTS.some((c) => c.id === x.SPECIES.chicken.first)) e4.push('species first chicken');
  let nc = 0; const used = {};
  const txt = fs.readFileSync('src/dishes_chicken.txt', 'utf8');
  for (const l of txt.split('\n')) {
    if (!l.trim() || l[0] === '#') continue; nc++;
    const f = l.split('|');
    if (f.length !== 7) { e4.push('fields(' + f.length + ') ' + l); continue; }
    if (!ccs.has(f[1])) e4.push('cc ' + l);
    if (!x.METHODS[f[2]]) e4.push('method ' + l);
    if (!cid.has(f[3])) e4.push('best ' + l);
    for (const a of (f[4] ? f[4].split(',') : [])) { if (!cid.has(a)) e4.push('alt ' + l); if (a === f[3]) e4.push('alt=best ' + l); }
    if (!f[5] || !f[6]) e4.push('gloss ' + l);
    const key = f[0].toLowerCase(); if (seen.has(key)) e4.push('dup dish ' + f[0]); seen.set(key, 1);
    used[f[3]] = (used[f[3]] || 0) + 1;
    const cut = x.CHICKEN.find((c) => c.id === f[3]); if (cut && !cut.m[f[2]]) e4.push('best cut lacks method: ' + f[0] + ' ' + f[3] + ' ' + f[2]);
  }
  for (const c of x.CHICKEN) if (!used[c.id]) e4.push('no dish for ' + c.id);
  if (!txt.includes('\n' + x.SPECIES.chicken.dish + '|')) e4.push('species dish chicken');
  console.log('chicken: cuts', x.CHICKEN.length, 'dishes', nc, 'errors', e4.length); console.log(e4.join('\n'));
}
