// The take for docs/demo/2026-12-24-demo-script.md. Actions are timed to the sentences they go with:
// a scene's action starts where its narration starts in the cut, and sentence k begins after the
// clips before it, each followed by 0.25 s (compose.py).
import fs from 'node:fs';
import {recordDemo} from './capture.mjs';
import {showCard} from './cards.mjs';

// The opening card changes with each spoken line, and uses only words and figures from those lines.
const CARDS = [
  '<p class="lead">A lost child or adult may remember very little</p><h1>a name · a train · a river</h1>',
  '<p class="lead">The name often</p><h1>sounds a bit wrong</h1><p class="lead">so an exact search fails</p>',
  '<p class="lead">In 2025</p><h1 class="figure">1,442</h1><p class="lead">mentally ill people reunited with their families</p><p class="small">one Mumbai foundation</p>',
  '<h1>Sounds Like Home</h1><p class="lead">turns such clues into places to call</p>',
];
const CARD_PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>card</title><style>
html,body{margin:0;width:100vw;height:100vh;background:#0B0D12;color:#E8EAF0;font-family:Arial,Helvetica,sans-serif;overflow:hidden}
#__demo_pointer{display:none!important}
.wrap{width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2.4vw;text-align:center;box-sizing:border-box;padding:0 8vw;animation:in .45s ease-out both}
h1{font-size:5vw;font-weight:700;letter-spacing:-.02em;margin:0}
h1.figure{font-size:12vw;line-height:1}
.lead{font-size:2.4vw;color:#AEB6C8;margin:0}
.small{font-size:1.7vw;color:#AEB6C8;margin:0}
@keyframes in{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
</style></head><body></body></html>`;

const LIVE = 'https://sounds-like-home.vercel.app';
const CODE = 'github.com/Dotman-Bei/sounds-like-home';
const ANSWER = 'Bareilly'; // invented, like the notes; typed into "Ask this next"
const results = JSON.parse(fs.readFileSync(new URL('../eval/results/results.json', import.meta.url), 'utf8'));

function wavSeconds(file) {
  const data = fs.readFileSync(file);
  let at = 12, rate = 0, size = 0;
  while (at + 8 <= data.length) {
    const id = data.toString('ascii', at, at + 4), length = data.readUInt32LE(at + 4);
    if (id === 'fmt ') rate = data.readUInt32LE(at + 16);
    if (id === 'data') size = length;
    at += 8 + length + (length % 2);
  }
  if (!rate || !size) throw new Error(`Unreadable narration clip: ${file}`);
  return size / rate;
}

function expect(ok, what) {
  if (!ok) throw new Error(`Gate failed: ${what}`);
}

await recordDemo(async ({page, plan, pointer, scene}) => {
  const starts = id => {
    const found = [0];
    plan.scenes.find(s => s.id === id).sentences.forEach((_, n) =>
      found.push(found[n] + wavSeconds(`build/voice/${id}-${n}.wav`) + 0.25));
    return found;
  };
  // Returns at(k, extra): wait until `extra` seconds after sentence k (from 0) begins.
  const clock = id => {
    const t = starts(id), zero = Date.now();
    return async (k, extra = 0) => {
      const left = zero + (t[k] + extra) * 1000 - Date.now();
      if (left > 0) await page.waitForTimeout(left);
    };
  };

  // Eased scroll, so the viewer can follow. `where` is the wanted distance of the element from the top.
  const glide = (locator, where = 74, ms = 900) => locator.evaluate((element, [where, ms]) => new Promise(done => {
    const from = scrollY;
    const to = Math.max(0, Math.min(element.getBoundingClientRect().top + scrollY - where,
      document.documentElement.scrollHeight - innerHeight));
    const began = performance.now();
    const step = now => {
      const t = Math.max(0, Math.min((now - began) / Math.max(ms, 1), 1)), e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
      window.scrollTo({top: from + (to - from) * e, behavior: 'instant'});
      if (t < 1) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  }), [where, ms]);

  const seen = async (locator, what) => {
    const box = await locator.boundingBox();
    expect(box && box.y >= 70 && box.y + box.height <= plan.viewport.height + 1, `${what} is not fully on screen`);
  };

  // ---- S0: the opening cards ------------------------------------------------------------------
  const card = n => page.evaluate(html => { document.body.innerHTML = `<div class="wrap">${html}</div>`; }, CARDS[n]);
  const firstCard = async () => {
    await page.goto('about:blank');
    await page.setContent(CARD_PAGE, {waitUntil: 'load'});
    await card(0);
  };
  await firstCard();
  await scene('s0', async () => {
    const at = clock('s0');
    for (let n = 1; n < CARDS.length; n++) {
      await at(n);
      await card(n);
    }
    await page.getByRole('heading', {name: 'Sounds Like Home'}).waitFor();
  }, {reset: firstCard});

  // ---- S1: the Story page ---------------------------------------------------------------------
  const openStory = async () => {
    await page.goto(`${plan.baseUrl}/story`);
    await page.locator('.story-caption button.action-main[aria-disabled="false"]').waitFor({timeout: 60000});
    await page.waitForTimeout(1500);
  };
  await openStory();
  await scene('s1', async () => {
    const at = clock('s1'), caption = page.locator('.story-caption');
    const press = async () => { await page.keyboard.press('ArrowRight'); };
    const ranks = () => caption.locator('.story-ranks li .rank').allTextContents();
    const wanted = results.lion_stations.rank_after_each_clue.map(String);
    for (const [clue, sentence] of [[1, 3], [2, 5], [3, 7]]) {
      await at(sentence);
      await press();
      await caption.getByText(`After clue ${clue}`).waitFor({timeout: 3000});
    }
    expect(JSON.stringify(await ranks()) === JSON.stringify(wanted), `ranks ${await ranks()} are not ${wanted}`);
    expect(results.lion_stations.rank !== 1, 'the home station is first');
    await caption.getByText(`is number ${results.lion_stations.rank} of 8,697`).waitFor({timeout: 3000});
    await at(9);
    await press(); // the answer
    await caption.getByText('The station was Burhanpur.', {exact: false}).waitFor({timeout: 3000});
    await at(10, 1.2);
    await press(); // "It took him 25 years."
    await at(11);
    await press(); // the 29.8-hour line
    await caption.getByText('29.8 hours', {exact: false}).waitFor({timeout: 3000});
  }, {reset: openStory});

  // ---- S2: the notes --------------------------------------------------------------------------
  const notesTitle = page.locator('#notes-title');
  const readButton = page.getByRole('button', {name: 'Read the notes'});
  const openFind = async () => {
    await page.goto(`${plan.baseUrl}/`);
    await page.getByRole('button', {name: 'English'}).waitFor({timeout: 60000});
    await glide(notesTitle, 74, 0);
    await page.waitForTimeout(800);
  };
  await openFind();
  await scene('s2', async () => {
    const at = clock('s2');
    await at(0, 0.8);
    await pointer.click(page.getByRole('button', {name: 'English'}));
    await seen(page.getByText('Invented example, written by an AI model.'), 'the invented-example label');
    await seen(page.getByRole('heading', {name: /outside AI model/}), 'the outside-AI warning');
    await at(1, 0.3);
    await pointer.click(readButton);
  }, {reset: openFind});

  // The wait for the AI model is between scenes, so it is cut.
  const clues = page.locator('li.clue'), quotes = page.locator('li.clue .quote');
  const lines = page.locator('.places:not(.places-old) details.line');
  const waitForList = async () => {
    await page.getByText(/clues? found/).waitFor({timeout: 120000});
    await lines.first().waitFor({timeout: 60000});
    await page.waitForTimeout(2500);
  };
  const readAgain = async () => {
    await openFind();
    await page.getByRole('button', {name: 'English'}).click();
    await readButton.click();
    await waitForList();
  };
  // Which question comes next depends on the AI model's guess. The invented answer names a town, so
  // the notes are read again, off camera, when the question is about something else.
  const townQuestion = async () => {
    for (let tries = 1; ; tries++) {
      const asked = await page.locator('.find-side h3').textContent();
      if (/town/i.test(asked)) return;
      expect(tries < 5, `no question about a town after ${tries} reads`);
      console.log(`The question was "${asked}". Reading again off camera.`);
      await readAgain();
    }
  };
  const openClues = async () => {
    await glide(page.locator('#clues-title'), 90, 0);
    await page.waitForTimeout(800);
  };
  try {
    await waitForList();
  } catch {
    console.log('The read on camera did not finish. Reading again off camera.');
    await readAgain();
  }
  await townQuestion();
  await openClues();

  // ---- S3: the clues --------------------------------------------------------------------------
  await scene('s3', async () => {
    const at = clock('s3');
    const guess = clues.filter({hasText: 'Guessed by the AI model'});
    expect(await quotes.count() >= 3, 'fewer than three clues show a quote');
    expect(await guess.count() === 1, 'no labelled AI guess');
    await pointer.move(quotes.nth(0));
    await at(0, 2.0);
    await pointer.move(quotes.nth(1));
    await at(1, 1.2);
    await pointer.move(quotes.nth(2));
    await at(2, -1.1);
    await glide(guess, 330, 1100);
    await pointer.move(guess.getByText('It counts only as a weak clue.', {exact: false}));
    await seen(guess, 'the AI guess');
  }, {reset: async () => { await readAgain(); await townQuestion(); await openClues(); }});

  // ---- S4: the shortlist and one follow-up answer ---------------------------------------------
  const openPlaces = async () => {
    await page.locator('details.line[open] > summary').evaluateAll(all => all.forEach(s => s.click()));
    await glide(page.locator('#places-title'), 74, 0);
    await page.mouse.move(800, 450);
    await page.waitForTimeout(800);
  };
  await openPlaces();
  await scene('s4', async () => {
    const at = clock('s4');
    const summary = line => line.locator(':scope > summary');
    const share = async n => Number((await summary(lines.nth(n)).locator(':scope > span').last().textContent()).replace('%', ''));
    expect(await lines.count() === 10, `${await lines.count()} lines, not ten`);
    expect(/town/i.test(await page.locator('.find-side h3').textContent()), 'the question is not about a town');
    let pick = -1;
    for (let i = 0; i < await lines.count() && pick < 0; i++) {
      const said = await lines.nth(i).locator(':scope > .line-body > .evidence > li > .label').allTextContents();
      if (said.some(s => /\bfor\b/i.test(s)) && said.some(s => /against/i.test(s))) pick = i;
    }
    expect(pick >= 0, 'no line shows both evidence for and against');
    const line = lines.nth(pick);
    const before = [await share(0), await share(1)];
    await at(0, 0.5);
    await pointer.move(page.locator('.places > p').first());
    await at(1);
    await pointer.move(summary(line));
    await at(2);
    await glide(line, 130, 900);
    await pointer.click(summary(line));
    await seen(line.locator(':scope > .line-body > .evidence'), 'the evidence');
    await at(3);
    await pointer.move(page.locator('.find-side h3'));
    await at(4, -1.2); // the new list should be up as the next sentence starts
    const box = page.locator('.find-side .ask input').first();
    await seen(box, 'the answer box');
    await pointer.click(box);
    await box.pressSequentially(ANSWER, {delay: 90});
    await pointer.click(page.getByRole('button', {name: 'Add this clue'}));
    await page.locator('li.clue').filter({has: page.locator(`input[value="${ANSWER}"]`)}).waitFor({timeout: 10000});
    await lines.first().waitFor({timeout: 10000});
    const [first, second] = [await share(0), await share(1)];
    console.log(`S4 opened line ${pick + 1}. Top two shares ${before} before the answer, ${[first, second]} after.`);
    expect(first >= 2 * second && first > before[0], `no village moved well ahead: ${first}% and ${second}%`);
    await seen(summary(lines.first()), 'the first line');
    await seen(lines.first().getByText(`sounds like “${ANSWER}”`, {exact: false}).first(), 'the new evidence');
    await at(6, 0.9); // the new top line stays on screen a little longer
    const notAnswer = page.getByText('This is a shortlist, not an answer.', {exact: false}).last();
    const rule = page.getByText('Whether to make contact is for the authorised caseworker', {exact: false});
    await glide(page.locator('.places > p').last(), 740, 1100);
    await pointer.move(notAnswer);
    await at(7);
    await pointer.move(rule);
    await seen(rule, 'the contact rule');
  }, {reset: async () => { await readAgain(); await townQuestion(); await openPlaces(); }});

  // ---- S5: the results ------------------------------------------------------------------------
  const openResults = async () => {
    await page.goto(`${plan.baseUrl}/results`);
    await page.getByRole('heading', {level: 1}).filter({hasText: '18'}).waitFor({timeout: 60000});
    await page.waitForTimeout(1000);
  };
  await openResults();
  await scene('s5', async () => {
    const at = clock('s5');
    const counts = page.locator('.counts .count span');
    const cell = (name, row) => page.getByRole('region', {name}).locator('tbody tr').nth(row).locator('td').nth(0);
    const label = n => page.locator('.counts > li').nth(n).locator('p').last();
    const method = (name, row) => page.getByRole('region', {name}).locator('tbody tr').nth(row).locator('th');
    const spelling = 'Held-out spellings', misheard = 'Mishearings written by an AI model';
    const shown = await counts.allTextContents();
    expect(shown.join() === '12,13,11', `counts read ${shown}`);
    const table = [];
    for (const [name, row] of [[spelling, 0], [spelling, 1], [misheard, 0], [misheard, 1]]) {
      table.push(await cell(name, row).textContent());
    }
    expect(table.join() === '31%,18%,47%,27%', `spelling tables read ${table}`);
    await at(0, 0.6);
    await pointer.move(page.locator('#new'));
    await at(1);
    await glide(page.locator('#new'), 90, 900);
    await pointer.move(label(0));
    await at(2);
    await pointer.move(label(1));
    await at(3);
    await pointer.move(label(2));
    await at(4);
    await glide(page.locator('#spelling'), 90, 1100);
    await pointer.move(method(spelling, 0));
    await at(5);
    await pointer.move(method(spelling, 1));
    await at(6, 0.8);
    await pointer.move(method(misheard, 0));
    await at(6, 4.8);
    await pointer.move(method(misheard, 1));
    await at(7);
    const miss = page.locator('li.case').filter({has: page.locator('li.miss', {hasText: 'Our ranking'})}).first();
    await glide(miss, 200, 1100);
    await pointer.move(miss.locator('li.miss', {hasText: 'Our ranking'}));
  }, {reset: openResults});

  // ---- S6: outro card -------------------------------------------------------------------------
  const outro = () => showCard(page, 'outro', {
    repo: LIVE,
    track: `Code: ${CODE} · Data: © OpenStreetMap contributors (ODbL), GeoNames (CC BY 4.0), `
      + 'datameet/railways (CC0), Local Government Directory (GODL-India)',
  });
  await outro();
  await scene('s6', async () => {
    await page.getByText(LIVE, {exact: true}).waitFor();
  }, {reset: outro});
});
