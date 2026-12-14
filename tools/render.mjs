/**
 * Снимает скриншоты страниц через headless Microsoft Edge (CDP).
 *
 * Пример:
 *   node tools/render.mjs --url http://127.0.0.1:3000/ --out docs/screenshots/home.png \
 *     --width 1440 --height 1000 --full
 *
 * Или пачкой из JSON-манифеста:
 *   node tools/render.mjs --manifest tools/screens.json
 *
 * Требует установленный Microsoft Edge. Запускайте вне файловой песочницы,
 * если headless-браузер не может создать sandbox-процессы.
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';

const EDGE_PATHS = [
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
];

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i += 1) {
    const key = argv[i];
    if (!key.startsWith('--')) continue;
    const name = key.slice(2);
    const next = argv[i + 1];
    if (!next || next.startsWith('--')) {
      args[name] = true;
    } else {
      args[name] = next;
      i += 1;
    }
  }
  return args;
}

const args = parseArgs(process.argv);
let shots;
if (args.manifest) {
  shots = JSON.parse(await fsp.readFile(args.manifest, 'utf8'));
} else if (args.url && (args.out || args.eval)) {
  shots = [
    {
      url: args.url,
      out: args.out,
      expr: args.eval,
      width: Number(args.width ?? 1440),
      height: Number(args.height ?? 1000),
      full: Boolean(args.full),
      mobile: Boolean(args.mobile),
      dpr: Number(args.dpr ?? 1),
    },
  ];
} else {
  console.error('Укажите --url и --out/eval либо --manifest.');
  process.exit(2);
}

const edge = EDGE_PATHS.find((candidate) => fs.existsSync(candidate));
if (!edge) {
  console.error('Microsoft Edge не найден.');
  process.exit(2);
}

const profileDir = await fsp.mkdtemp(path.join(os.tmpdir(), 'language-portal-edge-'));
const child = spawn(
  edge,
  [
    '--headless=new',
    '--disable-gpu',
    '--no-sandbox',
    '--hide-scrollbars',
    '--disable-crash-reporter',
    '--no-first-run',
    '--disable-extensions',
    '--disable-background-networking',
    '--remote-debugging-port=0',
    `--user-data-dir=${profileDir}`,
    'about:blank',
  ],
  { stdio: 'ignore', windowsHide: true },
);

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function waitForDebugPort() {
  const portFile = path.join(profileDir, 'DevToolsActivePort');
  for (let i = 0; i < 120; i += 1) {
    try {
      const text = await fsp.readFile(portFile, 'utf8');
      const port = Number(text.split(/\r?\n/)[0]);
      if (Number.isInteger(port) && port > 0) return port;
    } catch {
      // Edge ещё запускается.
    }
    await sleep(150);
  }
  throw new Error('Не дождались DevToolsActivePort.');
}

class Cdp {
  constructor(url) {
    this.url = url;
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    this.handlers = new Map();
  }

  async connect() {
    this.ws = new WebSocket(this.url);
    await new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve, { once: true });
      this.ws.addEventListener('error', reject, { once: true });
    });
    this.ws.addEventListener('message', (event) => {
      const message = JSON.parse(event.data);
      if (message.id) {
        const pending = this.pending.get(message.id);
        if (!pending) return;
        this.pending.delete(message.id);
        if (message.error) pending.reject(new Error(`${pending.method}: ${message.error.message}`));
        else pending.resolve(message.result);
        return;
      }
      this.events.push(message);
      const handlers = this.handlers.get(message.method) || [];
      handlers.forEach((handler) => handler(message.params));
    });
  }

  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject, method });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  on(method, handler) {
    const handlers = this.handlers.get(method) || [];
    handlers.push(handler);
    this.handlers.set(method, handlers);
  }

  once(method, timeoutMs = 15000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Таймаут события ${method}`)), timeoutMs);
      const handler = (params) => {
        clearTimeout(timer);
        this.handlers.set(
          method,
          (this.handlers.get(method) || []).filter((item) => item !== handler),
        );
        resolve(params);
      };
      this.on(method, handler);
    });
  }
}

async function evaluate(cdp, expression) {
  const result = await cdp.send('Runtime.evaluate', {
    expression,
    awaitPromise: true,
    returnByValue: true,
  });
  if (result.exceptionDetails) {
    throw new Error(`Ошибка в странице: ${result.exceptionDetails.text}`);
  }
  return result.result?.value;
}

let cdp;
let port;
const failures = [];
let exitCode = 0;

try {
  port = await waitForDebugPort();
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const target = targets.find((item) => item.type === 'page');
  if (!target) throw new Error('В Edge нет page-таргета.');
  cdp = new Cdp(target.webSocketDebuggerUrl);
  await cdp.connect();

  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Network.enable');
  await cdp.send('Log.enable');
  await cdp.send('Emulation.setEmulatedMedia', {
    features: [{ name: 'prefers-reduced-motion', value: 'reduce' }],
  });

  cdp.on('Runtime.exceptionThrown', (params) => {
    failures.push(`JS: ${params.exceptionDetails?.text || 'exception'}`);
  });
  cdp.on('Log.entryAdded', (params) => {
    if (params.entry?.level === 'error') failures.push(`LOG: ${params.entry.text}`);
  });
  cdp.on('Network.loadingFailed', (params) => {
    if (!params.canceled) failures.push(`NET: ${params.errorText} ${params.requestId}`);
  });

  for (const shot of shots) {
    const {
      url,
      out,
      width = 1440,
      height = 1000,
      full = false,
      mobile = false,
      dpr = 1,
      waitMs = 500,
      expr,
      action,
      scrollTo,
      waitAfterAction = 350,
    } = shot;

    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width,
      height,
      deviceScaleFactor: dpr,
      mobile,
      screenWidth: width,
      screenHeight: height,
    });

    const loaded = cdp.once('Page.loadEventFired', 20000);
    await cdp.send('Page.navigate', { url });
    await loaded;
    await sleep(waitMs);

    if (expr) {
      const result = await evaluate(cdp, expr);
      console.log(JSON.stringify(result ?? null));
      await sleep(150);
      continue;
    }

    if (action) {
      await evaluate(cdp, action);
      await sleep(waitAfterAction);
    }

    if (full) {
      // В полноэкранном снимке фиксируем шапку в начале страницы: это избегает
      // артефактов композитинга sticky-элементов и соответствует статичному макету.
      await evaluate(
        cdp,
        `(() => {
          const style = document.createElement('style');
          style.textContent = '.site-header { position: static !important; backdrop-filter: none !important; -webkit-backdrop-filter: none !important; background: #faf7f0 !important; }';
          document.head.appendChild(style);
        })()`,
      );
    }

    // Принудительно загружаем lazy-изображения и прокручиваем страницу,
    // чтобы к моменту съёмки всё было отрисовано.
    await evaluate(
      cdp,
      `(async () => {
        document.querySelectorAll('.reveal').forEach((el) => el.classList.add('is-visible'));
        document.querySelectorAll('img[loading="lazy"]').forEach((img) => { img.loading = 'eager'; });
        await new Promise((resolve) => setTimeout(resolve, 150));
        const step = Math.max(320, Math.floor(window.innerHeight * 0.8));
        for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
          window.scrollTo(0, y);
          await new Promise((resolve) => setTimeout(resolve, 80));
        }
        window.scrollTo(0, 0);
        await Promise.all([...document.images].map((img) => img.decode?.().catch(() => {})));
        await new Promise((resolve) => setTimeout(resolve, 250));
      })()`,
    );

    if (scrollTo) {
      await evaluate(
        cdp,
        `(() => {
          const el = document.querySelector(${JSON.stringify(scrollTo)});
          if (!el) return;
          const y = el.getBoundingClientRect().top + window.scrollY - 108;
          window.scrollTo(0, Math.max(0, y));
        })()`,
      );
      await sleep(350);
    }

    let clip;
    if (full) {
      const metrics = await cdp.send('Page.getLayoutMetrics');
      const size = metrics.cssContentSize || metrics.contentSize;
      clip = { x: 0, y: 0, width: size.width, height: size.height, scale: 1 };
    }

    const screenshot = await cdp.send('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: full,
      ...(clip ? { clip } : {}),
      fromSurface: true,
    });

    const destination = path.resolve(out);
    await fsp.mkdir(path.dirname(destination), { recursive: true });
    await fsp.writeFile(destination, Buffer.from(screenshot.data, 'base64'));
    console.log(`OK ${path.relative(process.cwd(), destination)} (${width}x${height}${full ? ', full page' : ''})`);

    // Даём странице шанс сообщить об ошибках, возникших при взаимодействии.
    await sleep(150);
  }

  if (failures.length) {
    console.error('\nОшибки страницы:');
    [...new Set(failures)].forEach((line) => console.error(`- ${line}`));
    exitCode = 1;
  }
} catch (error) {
  console.error(error);
  exitCode = 1;
} finally {
  try {
    await cdp?.send('Browser.close');
  } catch {
    // Браузер уже закрыт.
  }
  child.kill();
  await sleep(300);
  await fsp.rm(profileDir, { recursive: true, force: true }).catch(() => {});
  process.exit(exitCode);
}
