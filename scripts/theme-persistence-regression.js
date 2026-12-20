'use strict';

const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const electronBin = require('electron');
const CDP_PORT = 9322;

function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }

async function waitForPage(port, timeoutMs = 30000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json`);
      const pages = await res.json();
      const page = pages.find((p) => p.url && p.url.startsWith('http://127.0.0.1:'));
      if (page) return page;
    } catch (_) {}
    await sleep(300);
  }
  throw new Error(`CDP no disponible en puerto ${port}`);
}

async function withCdp(wsUrl, fn) {
  const ws = new WebSocket(wsUrl);
  let nextId = 1;
  const pending = new Map();
  ws.addEventListener('message', (event) => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(message.error.message));
      else resolve(message.result);
    }
  });
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve);
    ws.addEventListener('error', reject);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = nextId++;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = (expression) => send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  try {
    return await fn({ send, evaluate });
  } finally {
    try { ws.close(); } catch (_) {}
  }
}

function startElectron(dataDir, port, label) {
  const args = [
    `--remote-debugging-port=${port}`,
    path.join(__dirname, 'theme-regression-main.js'),
  ];
  if (process.platform === 'linux') {
    args.unshift('--no-sandbox', '--disable-gpu');
  }
  const logPath = path.join(os.tmpdir(), `electron-theme-reg-${label}-${port}.log`);
  const logFd = fs.openSync(logPath, 'w');
  const child = spawn(electronBin, args, {
    env: { ...process.env, CODEGUARD_DATA_DIR: dataDir },
    stdio: ['ignore', logFd, logFd],
  });
  child._logPath = logPath;
  child._logFd = logFd;
  return child;
}

async function waitExit(child, timeoutMs = 15000) {
  if (child.exitCode !== null) return child.exitCode;
  return await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('Electron no cerró a tiempo')), timeoutMs);
    child.once('exit', (code) => { clearTimeout(t); resolve(code); });
  });
}

async function stopChild(child) {
  if (!child || child.exitCode !== null) return;
  try { child.kill(); } catch (_) {}
  try { await waitExit(child, 5000); } catch (_) {
    try { child.kill('SIGKILL'); } catch (_) {}
  }
}

async function setThemeViaCdp(wsUrl, theme) {
  return await withCdp(wsUrl, async ({ evaluate }) => {
    const setResult = await evaluate(`(async () => {
      return await window.codeguardAPI.setTheme(${JSON.stringify(theme)});
    })()`);
    const getResult = await evaluate(`(async () => {
      return await window.codeguardAPI.getTheme();
    })()`);
    const dom = await evaluate(`document.documentElement.getAttribute('data-theme')`);
    return {
      setOk: setResult.result && setResult.result.value,
      getTheme: getResult.result && getResult.result.value,
      domTheme: dom.result && dom.result.value,
    };
  });
}

async function getThemeViaCdp(wsUrl) {
  return await withCdp(wsUrl, async ({ evaluate }) => {
    const getResult = await evaluate(`(async () => {
      return await window.codeguardAPI.getTheme();
    })()`);
    return getResult.result && getResult.result.value;
  });
}

async function closeViaCdp(wsUrl) {
  await withCdp(wsUrl, async ({ evaluate }) => {
    await evaluate('window.close()');
  }).catch(() => {});
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

async function main() {
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'cg-theme-regression-'));
  const prefPath = path.join(dataDir, 'ui-preferences.json');
  let child1;
  let child2;
  console.log(`[Test] dataDir=${dataDir}`);
  try {
    // 1) Arranque y cambio de tema por IPC real
    child1 = startElectron(dataDir, CDP_PORT, 'first');
    const page1 = await waitForPage(CDP_PORT);
    const result = await setThemeViaCdp(page1.webSocketDebuggerUrl, 'fantasy');
    console.log('[Test] set result:', JSON.stringify(result));
    assert(result.setOk === true, `setTheme devolvió ${JSON.stringify(result.setOk)}`);
    assert(result.getTheme === 'fantasy', `getTheme devolvió ${JSON.stringify(result.getTheme)}`);

    // 2) Archivo existe mientras la app corre
    const listing = fs.readdirSync(dataDir);
    console.log('[Test] dir listing during run:', JSON.stringify(listing));
    assert(fs.existsSync(prefPath), `ui-preferences.json no existe tras setTheme. listing=${JSON.stringify(listing)}`);
    const content1 = readJson(prefPath);
    assert(content1.theme === 'fantasy', `contenido inesperado: ${JSON.stringify(content1)}`);
    console.log('[Test] archivo existe durante ejecución');

    // 3) Cerrar y comprobar que sigue existiendo
    await closeViaCdp(page1.webSocketDebuggerUrl);
    await waitExit(child1);
    child1 = null;
    await sleep(300);
    const listingAfterClose = fs.readdirSync(dataDir);
    console.log('[Test] dir listing after close:', JSON.stringify(listingAfterClose));
    assert(fs.existsSync(prefPath), `ui-preferences.json no existe tras cerrar Electron. listing=${JSON.stringify(listingAfterClose)}`);
    const content2 = readJson(prefPath);
    assert(content2.theme === 'fantasy', `contenido tras cierre: ${JSON.stringify(content2)}`);
    console.log('[Test] archivo persiste tras cierre');

    // 4) Reiniciar y comprobar getTheme()
    child2 = startElectron(dataDir, CDP_PORT + 1, 'second');
    const page2 = await waitForPage(CDP_PORT + 1);
    const theme2 = await getThemeViaCdp(page2.webSocketDebuggerUrl);
    console.log('[Test] theme tras reinicio:', JSON.stringify(theme2));
    assert(theme2 === 'fantasy', `tema tras reinicio=${JSON.stringify(theme2)}`);
    await closeViaCdp(page2.webSocketDebuggerUrl);
    await waitExit(child2);
    child2 = null;

    console.log('THEME_PERSISTENCE_REGRESSION_OK');
  } finally {
    await stopChild(child1);
    await stopChild(child2);
    try { fs.rmSync(dataDir, { recursive: true, force: true }); } catch (_) {}
  }
}

main().catch((error) => {
  console.error('THEME_PERSISTENCE_REGRESSION_FAIL=' + error.message);
  console.error(error.stack);
  process.exit(1);
});
