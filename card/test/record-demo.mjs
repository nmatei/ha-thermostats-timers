// Makes the pictures and GIFs of the README from the test page, into
// docs/examples/. Needs Chrome, ffmpeg and playwright-core, which is not a
// dependency of the card:
//
//   cd card && npm install --no-save playwright-core && node test/record-demo.mjs
//
// The clock is a fake one that the script moves, so every run gives the same
// pictures and an evening passes in seconds.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const ROOT = fileURLToPath(new URL('../..', import.meta.url));
const OUT = join(ROOT, 'docs/examples');
const WIDTH = 520;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript' };

const server = createServer((request, response) => {
  const path = normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname));
  try {
    const body = readFileSync(join(ROOT, path));
    response.writeHead(200, { 'content-type': TYPES[extname(path)] ?? 'application/octet-stream' });
    response.end(body);
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const browser = await chromium.launch({ channel: 'chrome' });

async function open(query, height, time = '17:00') {
  const context = await browser.newContext({
    viewport: { width: WIDTH, height },
    deviceScaleFactor: 2,
    timezoneId: 'UTC',
  });
  const page = await context.newPage();
  await page.clock.install({ time: new Date(`2027-01-15T${time}:00Z`) });
  await page.goto(
    `http://127.0.0.1:${server.address().port}/card/test/test-page.html?demo&lang=en-GB&${query}`,
  );
  await page.waitForSelector('body[data-ready]', { state: 'attached' });
  await page.addStyleTag({
    content: `.bar, #log { display: none !important } body { padding: 12px }
      #cursor { position: fixed; z-index: 9; left: 0; top: 0; width: 22px; pointer-events: none }
      #cursor.down { filter: drop-shadow(0 0 6px var(--primary-color)) }
      #day { display: flex; align-items: center; gap: 14px; padding: 12px 16px; border-radius: 12px;
        border: 1px solid var(--divider-color); background: var(--card-background-color) }
      #day .clock { font-size: 1.7em; font-weight: 600; font-variant-numeric: tabular-nums }
      #day .entry { padding-left: 10px; border-left: 4px solid var(--primary-color); line-height: 1.35 }
      #day .entry small { color: var(--secondary-text-color) }
      #day .note { margin-left: auto; max-width: 170px; text-align: right; font-size: .9em;
        color: var(--secondary-text-color) }`,
  });
  return page;
}

/** Collects frames, each with the time it stays on screen. */
class Recorder {
  frames = [];
  mouse = { x: WIDTH * 0.55, y: 0 };

  constructor(page, height) {
    this.page = page;
    this.dir = mkdtempSync(join(tmpdir(), 'demo-'));
    this.mouse.y = height - 24;
  }

  async cursor() {
    await this.page.evaluate(() => {
      document.body.insertAdjacentHTML(
        'beforeend',
        '<svg id="cursor" viewBox="0 0 24 24"><path d="M5 2l14 11.5-6.3.7 3.6 7.1-2.7 1.3-3.5-7.1L5 20z" fill="#fff" stroke="#000" stroke-width="1.2"/></svg>',
      );
    });
    await this.place(this.mouse);
  }

  async place({ x, y }) {
    this.mouse = { x, y };
    await this.page.mouse.move(x, y);
    await this.page.evaluate(
      ([x, y]) => {
        // The arrow's tip is a little inside its drawing.
        document.getElementById('cursor').style.transform = `translate(${x - 4.5}px, ${y - 2}px)`;
      },
      [x, y],
    );
  }

  async frame(seconds) {
    const path = join(this.dir, `${String(this.frames.length).padStart(4, '0')}.png`);
    await this.page.screenshot({ path });
    this.frames.push({ path, seconds });
  }

  /** Stays on the picture while the page's clock runs. */
  async hold(seconds) {
    for (let i = 0; i < seconds; i++) {
      await this.settle(1000);
      await this.frame(1);
    }
  }

  /** Lets the page's clock run, then the CSS transitions finish. */
  async settle(ms) {
    await this.page.clock.runFor(ms);
    await this.page.waitForTimeout(220);
  }

  async moveTo(selector) {
    const box = await this.page.locator(selector).boundingBox();
    const from = this.mouse;
    const to = { x: box.x + box.width / 2, y: box.y + box.height / 2 };
    for (let i = 1; i <= 10; i++) {
      const eased = (1 - Math.cos((Math.PI * i) / 10)) / 2;
      await this.place({
        x: from.x + (to.x - from.x) * eased,
        y: from.y + (to.y - from.y) * eased,
      });
      await this.frame(0.05);
    }
    await this.settle(100);
    await this.frame(0.4);
  }

  async click(selector) {
    await this.moveTo(selector);
    await this.press();
  }

  async press() {
    const down = (on) =>
      this.page.evaluate(
        (on) => document.getElementById('cursor').classList.toggle('down', on),
        on,
      );
    await down(true);
    await this.page.mouse.down();
    // Long enough to see how the card shows a pressed button.
    await this.frame(0.25);
    await this.page.mouse.up();
    // An action takes 200 ms on the test page.
    await this.settle(250);
    await down(false);
    await this.frame(0.6);
  }

  save(name) {
    const list = this.frames.map(({ path, seconds }) => `file '${path}'\nduration ${seconds}`);
    // ffmpeg ignores the duration of the last entry unless it is repeated.
    list.push(`file '${this.frames.at(-1).path}'`);
    writeFileSync(join(this.dir, 'list.txt'), list.join('\n'));
    execFileSync('ffmpeg', [
      '-v',
      'error',
      '-y',
      '-f',
      'concat',
      '-safe',
      '0',
      '-i',
      join(this.dir, 'list.txt'),
      '-vf',
      'split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
      '-fps_mode',
      'vfr',
      '-loop',
      '0',
      join(OUT, name),
    ]);
    rmSync(this.dir, { recursive: true });
  }
}

/** The part of the page of the N-th device, in the order shown. */
const device = (index, selector) => `.device:nth-child(${index + 1}) ${selector}`;

async function picture(name, query) {
  const page = await open(query, 600);
  await page.waitForTimeout(300);
  await page.locator('ha-card').screenshot({ path: join(OUT, name) });
  await page.context().close();
}

async function record(name, query, height, time, story) {
  const page = await open(query, height, time);
  const recorder = new Recorder(page, height);
  await story(recorder, page);
  recorder.save(name);
  await page.context().close();
}

// The devices are sorted by name: Bedroom, Kitchen AC, Living room, Office.
const BUSY = 'timer=2&started=0&event=3&click=.device:nth-child(2) .pick';
await picture('card.png', BUSY);
await picture('card-light.png', `${BUSY}&theme=light`);

await record('start-timer.gif', '', 400, '17:00', async (r) => {
  await r.cursor();
  await r.hold(1);
  await r.click(device(2, '.pick'));
  await r.click(device(2, '.hour:nth-child(3)'));
  await r.hold(3);
  await r.click(device(2, '.stop'));
  await r.hold(1);
  await r.click(device(2, '.yes'));
  await r.hold(2);
});

await record('change-temperature.gif', 'timer=2', 400, '17:00', async (r) => {
  await r.cursor();
  await r.hold(1);
  await r.click(device(2, '.target'));
  await r.click(device(2, '.tune .value + .round'));
  await r.press();
  await r.press();
  await r.click(device(2, '.btn.primary'));
  await r.hold(2);
  await r.click(device(2, '.target'));
  await r.moveTo(device(2, '.save'));
  await r.hold(2);
  await r.press();
  await r.hold(2);
});

await record('calendar-event.gif', '', 420, '16:00', async (r, page) => {
  await page.evaluate(() =>
    document.getElementById('host').insertAdjacentHTML(
      'beforebegin',
      `<div id="day"><span class="clock"></span>
        <span class="entry">Movie night<br /><small>18:00 – 20:00 · living room</small></span>
        <span class="note"></span></div>`,
    ),
  );
  /** Moves the clock, then shows what the integration would have done by then. */
  const at = async (time, note, { event, current }, seconds) => {
    const [hours, minutes] = time.split(':').map(Number);
    const now = new Date(await page.evaluate(() => Date.now()));
    await page.clock.fastForward(Date.UTC(2027, 0, 15, hours, minutes) - now.getTime());
    await page.evaluate(
      ({ time, note, event, current }) => {
        document.querySelector('#day .clock').textContent = time;
        document.querySelector('#day .note').textContent = note;
        const { DEVICES, events, push } = window.testPage;
        DEVICES.find((device) => device.key === 'living_room').current = current;
        if (event) {
          events.living_room = {
            starts_at: '2027-01-15T18:00:00Z',
            ends_at: '2027-01-15T20:00:00Z',
            summary: 'Movie night',
          };
        } else {
          delete events.living_room;
        }
        push();
      },
      { time, note, event, current },
    );
    await r.settle(0);
    await r.frame(seconds);
  };
  const waiting = 'Keyword “living room”, starts 1 h before';
  const warming = 'Warming up for the event';
  const during = 'Event in progress';
  await at('16:30', waiting, { event: false, current: 19 }, 1.5);
  await at('16:45', waiting, { event: false, current: 19 }, 0.8);
  await at('17:00', warming, { event: true, current: 19 }, 2);
  await at('17:20', warming, { event: true, current: 19.5 }, 0.8);
  await at('17:40', warming, { event: true, current: 20.5 }, 0.8);
  await at('18:00', during, { event: true, current: 21 }, 2);
  await at('19:00', during, { event: true, current: 21 }, 1);
  await at('19:59', during, { event: true, current: 21 }, 1);
  await at('20:00', 'Event over: back to its schedule', { event: false, current: 21 }, 3);
});

await browser.close();
server.close();
