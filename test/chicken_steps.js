// Steps for tools_tour.js (STEPS=chicken_steps.js): switch to chicken and walk the main screens.
module.exports = async ({ pg, shot, tool, logs }) => {
  await shot('beef_home');
  await pg.click('#species [data-sp="chicken"]');
  await pg.waitForFunction('window.__shop.has("chicken")', null, { timeout: 60000 }).catch(() => logs.push('chicken pack did not load'));
  await shot('chicken_home');
  await pg.click('#views [data-v="cow"]'); await shot('chicken_hen');
  await pg.click('#views [data-v="case"]'); await shot('chicken_case');
  await pg.click('#tabs button:nth-child(2)'); await pg.click('#views [data-v="block"]'); await shot('chicken_cut');
  await pg.click('#tabs button:nth-child(4)'); await pg.click('tr[data-cut="aen"]'); await pg.click('#views [data-v="cow"]'); await shot('chicken_whole');
  await pg.click('#tabs button:nth-child(4)'); await pg.click('tr[data-cut="afi"]'); await shot('chicken_internal');
  await pg.click('#tabs button:nth-child(3)'); await shot('chicken_dishes');
  await pg.click('#tabs button:nth-child(4)'); await shot('chicken_translator');
  await pg.click('#tabs button:nth-child(1)'); await pg.click('#methods [data-method="crisp"]'); await shot('chicken_crisp');
  await tool('done'); await pg.click('#dnChips [data-lvl="3"]'); await shot('chicken_done');
  await tool('calc'); await shot('chicken_calc');
  await tool('cmp'); await shot('chicken_cmp');
  await tool('quiz'); for (let i = 0; i < 9; i++) { const o = await pg.$('.quiz button:not([disabled])'); if (o) await o.click(); else await pg.mouse.click(400, 400); const nx = await pg.$('[data-qz="next"]'); if (!nx) await pg.mouse.click(300, 430); const n2 = await pg.$('[data-qz="next"]'); if (n2) await n2.click(); else break; }
  await shot('chicken_quiz_end');
  // search across species, then back to beef
  await pg.click('#tabs button:nth-child(1)'); await pg.fill('#q', 'brisket'); await pg.press('#q', 'Enter'); await shot('back_to_beef');
  logs.push('species now: ' + await pg.evaluate(() => document.querySelector('#species [aria-pressed="true"]').dataset.sp));
  await pg.click('#tabs button:nth-child(1)'); await pg.fill('#q', 'alitas'); await pg.press('#q', 'Enter'); await shot('search_chicken');
  logs.push('species now: ' + await pg.evaluate(() => document.querySelector('#species [aria-pressed="true"]').dataset.sp));
};
