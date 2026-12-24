// The take for docs/demo/2026-12-24-demo-script.md. Actions are timed to the sentences they go with:
// a scene's action starts where its narration starts in the cut, and sentence k begins after the
// clips before it, each followed by 0.25 s (compose.py).
import fs from 'node:fs';
import {recordDemo} from './capture.mjs';
import {showCard} from './cards.mjs';

const LIVE = 'https://sounds-like-home.vercel.app';
const CODE = 'github.com/Dotman-Bei/sounds-like-home';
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
      const t = Math.min((now - began) / ms, 1), e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
      window.scrollTo({top: from + (to - from) * e, behavior: 'instant'});
      if (t < 1) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  }), [where, ms]);

  const seen = async (locator, what) => {
    const box = await locator.boundingBox();
    expect(box && box.y >= 70 && box.y + box.height <= plan.viewport.height + 1, `${what} is not fully on screen`);
  };

  // ---- S0: title card -------------------------------------------------------------------------
  const title = () => showCard(page, 'title', {project: 'Sounds Like Home', claim: 'From half-remembered clues to places to call.'});
  await title();
  await scene('s0', async () => {
    await page.getByRole('heading', {name: 'Sounds Like Home'}).waitFor();
  }, {reset: title});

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
    await at(2);
    await pointer.move(clues.nth(0).locator('input').first());
    await at(2, 1.6);
    await glide(guess, 330, 1100);
    await pointer.move(page.getByRole('button', {name: 'A name', exact: true}));
    await at(3);
    await pointer.move(guess.getByText('It counts only as a weak clue.', {exact: false}));
    await seen(guess, 'the AI guess');
  }, {reset: async () => { await readAgain(); await openClues(); }});

  // ---- S4: the shortlist ----------------------------------------------------------------------
  const openPlaces = async () => {
    await page.locator('details.line[open] > summary').evaluateAll(all => all.forEach(s => s.click()));
    await glide(page.locator('#places-title'), 74, 0);
    await page.mouse.move(800, 450);
    await page.waitForTimeout(800);
  };
  await openPlaces();
  await scene('s4', async () => {
    const at = clock('s4');
    expect(await lines.count() === 10, `${await lines.count()} lines, not ten`);
    let pick = -1;
    for (let i = 0; i < await lines.count() && pick < 0; i++) {
      const said = await lines.nth(i).locator('.line-body > .evidence > li > .label').allTextContents();
      if (said.some(s => /\bfor\b/i.test(s)) && said.some(s => /against/i.test(s))) pick = i;
    }
    expect(pick >= 0, 'no line shows both evidence for and against');
    const line = lines.nth(pick);
    await at(0, 0.5);
    await pointer.move(page.locator('.places > p').first());
    await at(1);
    await pointer.move(line.locator('summary'));
    await at(2);
    await glide(line, 130, 900);
    await pointer.click(line.locator('summary'));
    console.log(`S4 opens line ${pick + 1}.`);
    await seen(line.locator('.evidence').first(), 'the evidence');
    await at(3);
    await pointer.move(page.locator('.find-side h3'));
    await at(4);
    const notAnswer = page.getByText('This is a shortlist, not an answer.', {exact: false}).last();
    const rule = page.getByText('Whether to make contact is for the authorised caseworker', {exact: false});
    await glide(page.locator('.places > p').last(), 740, 1100);
    await pointer.move(notAnswer);
    await at(5);
    await pointer.move(rule);
    await seen(rule, 'the contact rule');
  }, {reset: async () => { await readAgain(); await openPlaces(); }});

  // ---- S5: the results ------------------------------------------------------------------------
  const openResults = async () => {
    await page.goto(`${plan.baseUrl}/results`);
    await page.getByRole('heading', {level: 1}).filter({hasText: '18'}).waitFor({timeout: 60000});
    await page.mouse.move(800, 450);
    await page.waitForTimeout(1000);
  };
  await openResults();
  await scene('s5', async () => {
    const at = clock('s5');
    const counts = page.locator('.counts .count span');
    const cell = (name, row) => page.getByRole('region', {name}).locator('tbody tr').nth(row).locator('td').nth(0);
    const spelling = 'Held-out spellings', misheard = 'Mishearings written by an AI model';
    const shown = await counts.allTextContents();
    expect(shown.join() === '12,13,11', `counts read ${shown}`);
    const table = [];
    for (const [name, row] of [[spelling, 0], [spelling, 1], [misheard, 0], [misheard, 1]]) {
      table.push(await cell(name, row).textContent());
    }
    expect(table.join() === '31%,18%,47%,27%', `spelling tables read ${table}`);
    await at(0, 0.6);
    await pointer.move(page.getByRole('heading', {level: 1}));
    await at(1);
    await glide(page.locator('#new'), 90, 900);
    await pointer.move(counts.nth(0));
    await at(2);
    await pointer.move(counts.nth(1));
    await at(3);
    await pointer.move(counts.nth(2));
    await at(4);
    await glide(page.locator('#spelling'), 90, 1100);
    await pointer.move(cell(spelling, 0));
    await at(5);
    await pointer.move(cell(spelling, 1));
    await at(6, 0.8);
    await pointer.move(cell(misheard, 0));
    await at(6, 4.8);
    await pointer.move(cell(misheard, 1));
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
