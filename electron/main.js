const {
  app,
  BrowserWindow,
  ipcMain,
  dialog,
  shell,
  Notification,
  Menu
} = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const http = require('http');
const net = require('net');
const { performance } = require('perf_hooks');
const { isTrustedIpcSender } = require('./ipc-security');
const { getChildStartupFailure } = require('./process-health');
const { resolveBackupPath } = require('./restore-backup');
const { FILE_NAME: THEME_FILE, readTheme, writeTheme, resolveDataDir } = require('./theme-preference');
const { isAllowedExternalUrl } = require('./external-links');
const {
  parseBootEvent,
  formatBootMessage,
  startupTimeoutMs,
  describeHealth
} = require('./startup-status');
const { createStartupProgress } = require('./startup-progress');
const { classifyInteractiveSignal, shouldAcceptInteractiveSignal } = require('./startup-ipc');

let mainWindow = null;
let splashWindow = null;
let djangoProcess = null;
let djangoPort = null;
let syncProcess = null;
let syncTimer = null;
let syncInitialTimer = null;
let syncStatus = { state: 'idle', message: 'Sin comprobaciones recientes.', checkedAt: null };
let quitting = false;
let restoring = false;
let startupStartedAt = 0;
let lastBootMessage = '';
let lastHealth = null;
let splashReady = false;
let splashFrameReady = false;
let lastDjangoError = '';

const PERF_T0 = performance.now();
const startupPerf = {
  process_start_iso: new Date().toISOString(),
  marks_ms: {},
};

function perfMark(name, extra = {}) {
  const ms = Math.round((performance.now() - PERF_T0) * 100) / 100;
  startupPerf.marks_ms[name] = ms;
  Object.assign(startupPerf, extra);
  console.log(`[Startup] ${name} ${ms}ms`);
  return ms;
}

function writeStartupPerf(extra = {}) {
  try {
    Object.assign(startupPerf, extra);
    startupPerf.written_at_iso = new Date().toISOString();
    const dir = dataDir();
    fs.writeFileSync(
      path.join(dir, 'startup-perf-electron.json'),
      JSON.stringify(startupPerf, null, 2),
      'utf-8'
    );
  } catch (error) {
    console.warn('[Startup] No se pudo escribir startup-perf-electron.json:', error.message);
  }
}
perfMark('electron_main_loaded');

const startupProgress = createStartupProgress();
const startupState = startupProgress.state;

function renderTerminalProgress(payload) {
  if (!process.stdout.isTTY) return;
  const pct = String(payload.percent).padStart(3, ' ');
  const width = 20;
  const filled = Math.round((payload.percent / 100) * width);
  const bar = '█'.repeat(filled) + '░'.repeat(width - filled);
  const task = (payload.task || '').slice(0, 50);
  const line = `\r[CodeGuard] [${bar}] ${pct}% ${task}`;
  try { process.stdout.write(line.padEnd(100)); if (payload.percent === 100) process.stdout.write('\n'); } catch (_e) {}
}

function emitStartupProgress(update = {}) {
  if (startupPerf.marks_ms.app_interactive) update.interactive = true;
  const payload = startupProgress.update(update);
  const targets = [splashWindow, mainWindow];
  for (const win of targets) {
    if (win && !win.isDestroyed() && win.webContents) {
      win.webContents.send('startup-progress', payload);
    }
  }
  renderTerminalProgress(payload);
}

const DJANGO_HOST = '127.0.0.1';
const SYNC_POLL_INTERVAL_MS = 5 * 60 * 1000;
const SYNC_INITIAL_DELAY_MS = 30 * 1000;
const THEME_IDS = [
  'light', 'dark', 'high-contrast', 'retro-pixel', 'cyberpunk', 'fantasy',
  'sci-fi', 'warrior', 'mage', 'rogue', 'paladin', 'dark-mage'
];
const THEMES = [
  ['light', 'Claro Diurno'],
  ['dark', 'Oscuro Nocturno'],
  ['high-contrast', 'Alto Contraste'],
  ['retro-pixel', 'Retro Pixel'],
  ['cyberpunk', 'Cyberpunk'],
  ['fantasy', 'Reino Fantasía'],
  ['sci-fi', 'Ciencia Ficción'],
  ['warrior', 'Guerrero'],
  ['mage', 'Mago'],
  ['rogue', 'Pícaro'],
  ['paladin', 'Paladín'],
  ['dark-mage', 'Oscuro Mago']
];

function projectRoot() {
  return path.join(__dirname, '..');
}

function dataDir() {
  const dir = resolveDataDir({
    envDataDir: process.env.CODEGUARD_DATA_DIR,
    isPackaged: app.isPackaged,
    userDataDir: app.getPath('userData'),
    projectDataDir: path.join(projectRoot(), 'data'),
  });
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function themePreferencePath() {
  return path.join(dataDir(), THEME_FILE);
}

function storedTheme() {
  return readTheme(themePreferencePath(), THEME_IDS);
}

function persistTheme(theme) {
  if (!THEME_IDS.includes(theme)) return false;
  try {
    writeTheme(themePreferencePath(), theme, THEME_IDS);
    console.log(`[Theme] Preferencia guardada: ${THEME_FILE}`);
    return true;
  } catch (error) {
    console.error('[Theme] No se pudo guardar la preferencia:', error.message);
    return false;
  }
}

function iconPath() {
  const candidate = path.join(projectRoot(), 'static', 'icons', 'icon.png');
  return fs.existsSync(candidate) ? candidate : undefined;
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const server = net.createServer();
    server.unref();
    server.on('error', reject);
    server.listen(0, DJANGO_HOST, () => {
      const { port } = server.address();
      server.close(() => resolve(port));
    });
  });
}

function waitForServer(url, child, timeoutMs = startupTimeoutMs()) {
  const started = Date.now();
  let lastProgressAt = 0;
  let lastHealthState = '';

  const reportProgress = (force = false) => {
    const now = Date.now();
    if (!force && now - lastProgressAt < 1000) return;
    lastProgressAt = now;
    const elapsed = Math.round((now - started) / 1000);
    const detail = describeHealth(lastHealth);
    updateSplash(
      `Comprobando el servidor local… ${elapsed} s`,
      detail || lastBootMessage || 'El servidor está iniciando en 127.0.0.1.'
    );
  };

  return new Promise((resolve, reject) => {
    const retry = () => {
      const startupFailure = getChildStartupFailure(child);
      if (startupFailure) {
        reject(startupFailure);
        return;
      }
      if (Date.now() - started > timeoutMs) {
        const detail = describeHealth(lastHealth);
        reject(new Error(
          `El servidor local no superó la comprobación de salud en ${Math.round(timeoutMs / 1000)} s.` +
          (detail ? ` Estado: ${detail}.` : '') +
          ' Revisa la inicialización de la base de datos y el roadmap.'
        ));
        return;
      }
      reportProgress();
      setTimeout(attempt, 250);
    };

    const attempt = () => {
      let retryScheduled = false;
      const scheduleRetry = () => {
        if (retryScheduled) return;
        retryScheduled = true;
        retry();
      };

      const request = http.get(url, { timeout: 3000 }, (response) => {
        let body = '';
        response.setEncoding('utf8');
        response.on('data', chunk => {
          if (body.length < 4096) body += chunk;
        });
        response.on('end', () => {
          let health = null;
          try {
            health = JSON.parse(body);
          } catch (_error) {
            health = null;
          }
          if (health && typeof health === 'object') {
            lastHealth = health;
            const summary = describeHealth(health);
            if (summary && summary !== lastHealthState) {
              lastHealthState = summary;
              updateSplash('Comprobando el estado del perfil…', summary);
            }
          }
          if (response.statusCode !== 200) {
            if (!startupPerf.marks_ms.healthz_first_response) {
              perfMark('healthz_first_response', { healthz_first_status: response.statusCode });
            }
            scheduleRetry();
            return;
          }
          if (!startupPerf.marks_ms.healthz_first_200) {
            perfMark('healthz_first_200');
          }
          const ready = health &&
            health.status === 'ok' &&
            health.database === 'ok' &&
            health.migrations === 'ok' &&
            health.roadmap === 'ok';
          if (ready) resolve();
          else scheduleRetry();
        });
      });
      request.on('error', scheduleRetry);
      request.on('timeout', () => {
        request.destroy();
        scheduleRetry();
      });
    };

    attempt();
  });
}

function updateSplash(message, detail, phaseUpdate) {
  lastBootMessage = message || lastBootMessage;
  const task = typeof message === 'string' ? message.slice(0, 240) : startupState.task;
  const det = typeof detail === 'string' ? detail.slice(0, 300) : startupState.detail;
  const update = { task, detail: det, ...(phaseUpdate || {}) };
  emitStartupProgress(update);
  const win = splashWindow && !splashWindow.isDestroyed() ? splashWindow : (mainWindow && !mainWindow.isDestroyed() ? mainWindow : null);
  if (!win || !splashReady) return;
  const script = `(() => { if (window.__codeguardSetProgress) window.__codeguardSetProgress(${JSON.stringify({task, detail: det, ...(phaseUpdate||{})})}); })();`;
  win.webContents.executeJavaScript(script, true).catch(() => {});
}

function attachProcessLogs(child) {
  let stdoutBuffer = '';

  const handleLine = (line) => {
    if (!line) return;
    console.log(`[Django] ${line}`);
    if (line.startsWith('[CodeGuard PERF] ')) {
      try {
        const payload = JSON.parse(line.slice('[CodeGuard PERF] '.length));
        if (payload && payload.phase) {
          perfMark(`server_${payload.phase}`, payload);
        }
      } catch (_e) {
        // ignore
      }
    }
    const event = parseBootEvent(line);
    if (!event) return;
    perfMark(`boot_${event.phase}_${event.status}`, event);
    const phaseMap = { database: 'database', profile: 'profile', roadmap: 'roadmap', content: 'roadmap', ready: 'services' };
    const splashPhase = phaseMap[event.phase];
    let phaseStatus = 'active';
    if (event.status === 'ready' || event.status === 'ok' || event.status === 'loaded' || event.status === 'seeded') phaseStatus = 'done';
    if (event.status === 'unavailable' || event.status === 'error') phaseStatus = 'error';
    const message = formatBootMessage(event);
    const detail = describeHealth(lastHealth) || '';
    if (message) {
      console.log(`[Startup] ${event.phase}:${event.status} ${message}`);
      updateSplash(message, detail, splashPhase ? { phase: splashPhase, status: phaseStatus } : undefined);
    } else if (splashPhase) {
      emitStartupProgress({ phase: splashPhase, status: phaseStatus, detail });
    }
  };

  child.stdout.on('data', (data) => {
    stdoutBuffer += data.toString();
    const lines = stdoutBuffer.split(/\r?\n/);
    stdoutBuffer = lines.pop() || '';
    if (stdoutBuffer.length > 8192) stdoutBuffer = stdoutBuffer.slice(-8192);
    lines.forEach(handleLine);
  });
  child.stderr.on('data', (data) => {
    const line = data.toString().trim();
    if (!line) return;
    console.error(`[Django ERR] ${line.slice(0, 2000)}`);
    if (/ERROR|Traceback|OperationalError|Exception|Error/i.test(line)) {
      lastDjangoError = line.slice(-500);
    }
  });
  child.on('error', (error) => {
    child.spawnError = error;
    console.error('[Django] No se pudo iniciar el proceso:', error);
  });
  child.on('close', (code) => {
    if (stdoutBuffer) handleLine(stdoutBuffer);
    console.log(`[Django] Proceso terminado con código ${code}`);
    djangoProcess = null;
  });
}

async function startDjango() {
  const started = Date.now();
  djangoPort = await getFreePort();
  perfMark('django_port_allocated', { django_port: djangoPort });
  updateSplash('Iniciando el servidor local…', 'El servidor escuchará solo en 127.0.0.1.');
  const env = {
    ...process.env,
    DJANGO_SETTINGS_MODULE: app.isPackaged
      ? 'config.settings.desktop'
      : 'config.settings.development',
    CODEGUARD_DATA_DIR: dataDir(),
    CODEGUARD_PORT: String(djangoPort),
    PYTHONUNBUFFERED: '1'
  };

  if (app.isPackaged) {
    const serverDir = path.join(process.resourcesPath, 'server');
    const executable = process.platform === 'win32'
      ? 'CodeGuardServer.exe'
      : 'CodeGuardServer';
    const serverPath = path.join(serverDir, executable);

    if (!fs.existsSync(serverPath)) {
      throw new Error(
        `No se encontró el servidor local empaquetado en:\n${serverPath}\n\n` +
        'Vuelve a generar el paquete con build_windows.bat.'
      );
    }

    perfMark('django_spawn_start', { packaged: true });
    djangoProcess = spawn(serverPath, [], {
      cwd: serverDir,
      env,
      stdio: ['ignore', 'pipe', 'pipe'],
      windowsHide: true
    });
  } else {
    let pythonPath = process.env.CODEGUARD_PYTHON;
    if (!pythonPath) {
      pythonPath = process.platform === 'win32'
        ? path.join(projectRoot(), '.venv', 'Scripts', 'python.exe')
        : path.join(projectRoot(), '.venv', 'bin', 'python');
    }
    if (!fs.existsSync(pythonPath)) {
      pythonPath = process.platform === 'win32' ? 'python' : 'python3';
    }

    // En desarrollo se usa el mismo punto de entrada que en el paquete:
    // migraciones pendientes, propietario local y verificación del roadmap.
    // Así un perfil limpio también funciona con `npm start`.
    perfMark('django_spawn_start', { packaged: false });
    djangoProcess = spawn(
      pythonPath,
      [path.join(projectRoot(), 'server_entry.py')],
      {
        cwd: projectRoot(),
        env,
        stdio: ['ignore', 'pipe', 'pipe'],
        detached: process.platform !== 'win32'
      }
    );
  }
  perfMark('django_spawned', { django_pid: djangoProcess.pid });
  emitStartupProgress({ phase: 'services', status: 'active', task: 'Iniciando el servidor local…', detail: 'Arrancando los servicios de aprendizaje.' });

  attachProcessLogs(djangoProcess);

  await waitForServer(`http://${DJANGO_HOST}:${djangoPort}/healthz/`, djangoProcess);
  perfMark('healthz_ready');
  emitStartupProgress({ phase: 'services', status: 'done', task: 'Servidor local listo', detail: 'Los servicios locales están disponibles.' });
  console.log(`[Startup] Servidor Django listo en ${Date.now() - started} ms.`);
  return `http://${DJANGO_HOST}:${djangoPort}`;
}

function emitKnowledgeSyncStatus(state, message, checkedAt = syncStatus.checkedAt) {
  syncStatus = { state, message, checkedAt };
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('knowledge-sync-status', syncStatus);
  }
}

function syncConfiguration() {
  const channel = (process.env.CODEGUARD_SYNC_CHANNEL || 'stable').trim();
  const manifestUrl = (process.env.CODEGUARD_SYNC_MANIFEST_URL || '').trim();
  const signatureUrl = (process.env.CODEGUARD_SYNC_SIGNATURE_URL || '').trim();
  const hosts = (process.env.CODEGUARD_SYNC_ALLOWED_HOSTS || '')
    .split(',')
    .map(host => host.trim())
    .filter(Boolean);
  let trustedKeys;
  try {
    trustedKeys = JSON.parse(process.env.CODEGUARD_SYNC_TRUSTED_PUBLIC_KEYS || '');
  } catch (_error) {
    return null;
  }
  const normalizeHost = host => host.toLowerCase().endsWith('.') ? host.slice(0, -1).toLowerCase() : host.toLowerCase();
  const allowedHosts = new Set(hosts.map(normalizeHost));
  const validEndpoint = value => {
    try {
      const parsed = new URL(value);
      return parsed.protocol === 'https:' &&
        allowedHosts.has(normalizeHost(parsed.hostname)) &&
        !parsed.username &&
        !parsed.password &&
        (!parsed.port || parsed.port === '443') &&
        !parsed.hash;
    } catch (_error) {
      return false;
    }
  };
  if (
    !['stable', 'beta'].includes(channel) ||
    !validEndpoint(manifestUrl) ||
    !validEndpoint(signatureUrl) ||
    hosts.length === 0 ||
    !trustedKeys ||
    Array.isArray(trustedKeys) ||
    typeof trustedKeys !== 'object' ||
    Object.keys(trustedKeys).length === 0
  ) {
    return null;
  }
  return { channel };
}

function syncEnvironment() {
  return {
    ...process.env,
    DJANGO_SETTINGS_MODULE: app.isPackaged
      ? 'config.settings.desktop'
      : 'config.settings.development',
    CODEGUARD_DATA_DIR: dataDir(),
    CODEGUARD_APP_VERSION: app.getVersion(),
    PYTHONUNBUFFERED: '1'
  };
}

function startKnowledgeSync(force = false) {
  if (quitting) return false;
  if (syncProcess) {
    emitKnowledgeSyncStatus('running', 'Ya hay una sincronización en curso.');
    return false;
  }

  const config = syncConfiguration();
  if (!config) {
    emitKnowledgeSyncStatus(
      'not-configured',
      'Actualizaciones automáticas desactivadas: falta la configuración de distribución de confianza.'
    );
    return false;
  }

  const env = syncEnvironment();
  env.CODEGUARD_SYNC_CHANNEL = config.channel;
  let executable;
  let args;
  let cwd;

  if (app.isPackaged) {
    const serverDir = path.join(process.resourcesPath, 'server');
    executable = path.join(
      serverDir,
      process.platform === 'win32' ? 'CodeGuardServer.exe' : 'CodeGuardServer'
    );
    if (!fs.existsSync(executable)) {
      emitKnowledgeSyncStatus('error', 'No se encontró el ejecutable local de sincronización.', new Date().toISOString());
      return false;
    }
    args = ['--sync-knowledge'];
    cwd = serverDir;
  } else {
    executable = process.env.CODEGUARD_PYTHON || (
      process.platform === 'win32'
        ? path.join(projectRoot(), '.venv', 'Scripts', 'python.exe')
        : path.join(projectRoot(), '.venv', 'bin', 'python')
    );
    if (!fs.existsSync(executable)) {
      executable = process.platform === 'win32' ? 'python' : 'python3';
    }
    args = [
      path.join(projectRoot(), 'manage.py'),
      'sincronizar_conocimiento',
      '--channel',
      config.channel
    ];
    cwd = projectRoot();
  }

  if (force && !app.isPackaged) args.push('--force');
  env.CODEGUARD_SYNC_FORCE = force ? '1' : '0';

  const startedAt = new Date().toISOString();
  emitKnowledgeSyncStatus('running', 'Comprobando actualizaciones de conocimiento…', startedAt);

  try {
    syncProcess = spawn(executable, args, {
      cwd,
      env,
      stdio: ['ignore', 'pipe', 'pipe'],
      windowsHide: true
    });
  } catch (error) {
    syncProcess = null;
    console.error('[Knowledge Sync] No se pudo iniciar el proceso:', error);
    emitKnowledgeSyncStatus('error', 'No se pudo iniciar la comprobación de actualizaciones.', startedAt);
    return false;
  }

  let stderr = '';
  syncProcess.stdout.on('data', data => {
    const line = data.toString().trim();
    if (line) console.log('[Knowledge Sync]', line.slice(0, 1000));
  });
  syncProcess.stderr.on('data', data => {
    stderr = (stderr + data.toString()).slice(-3000);
    console.error('[Knowledge Sync ERR]', data.toString().trim().slice(0, 1000));
  });
  syncProcess.on('error', error => {
    console.error('[Knowledge Sync] Error de proceso:', error);
    emitKnowledgeSyncStatus('error', 'No se pudo completar la comprobación de actualizaciones.', startedAt);
  });
  syncProcess.on('close', code => {
    syncProcess = null;
    if (quitting) return;
    if (code === 0) {
      emitKnowledgeSyncStatus('success', 'Comprobación de conocimiento completada.', startedAt);
    } else {
      const safeDetail = stderr.includes('Sincronización no completada')
        ? 'El servicio de conocimiento no pudo completar la actualización.'
        : 'No fue posible comprobar las actualizaciones; se conserva el contenido local.';
      emitKnowledgeSyncStatus('error', safeDetail, startedAt);
    }
  });
  return true;
}

function scheduleKnowledgeSync() {
  if (syncTimer) return;
  // La primera consulta ocurre después de que la interfaz y Django estén disponibles.
  syncInitialTimer = setTimeout(() => {
    syncInitialTimer = null;
    startKnowledgeSync(false);
  }, SYNC_INITIAL_DELAY_MS);
  syncInitialTimer.unref();
  syncTimer = setInterval(() => startKnowledgeSync(false), SYNC_POLL_INTERVAL_MS);
  syncTimer.unref();
}

function stopKnowledgeSync() {
  if (syncInitialTimer) {
    clearTimeout(syncInitialTimer);
    syncInitialTimer = null;
  }
  if (syncTimer) {
    clearInterval(syncTimer);
    syncTimer = null;
  }
  if (syncProcess) {
    const child = syncProcess;
    syncProcess = null;
    try {
      child.kill('SIGTERM');
    } catch (_error) {
      // El proceso puede haber terminado durante el cierre.
    }
  }
}

function stopDjango() {
  if (!djangoProcess) return;
  const child = djangoProcess;
  djangoProcess = null;

  try {
    if (process.platform === 'win32') {
      spawn('taskkill', ['/PID', String(child.pid), '/F', '/T'], {
        windowsHide: true,
        stdio: 'ignore'
      });
    } else {
      // El proceso se lanzó con detached=true: matar todo el grupo.
      try {
        process.kill(-child.pid, 'SIGTERM');
      } catch (_error) {
        child.kill('SIGTERM');
      }
      setTimeout(() => {
        try {
          process.kill(-child.pid, 'SIGKILL');
        } catch (_error) {
          // El proceso ya terminó.
        }
      }, 3000).unref();
    }
  } catch (error) {
    console.error('[Django] Error al detener el servidor:', error);
  }
}

function restoreCommand(backupPath) {
  if (app.isPackaged) {
    const serverDir = path.join(process.resourcesPath, 'server');
    const executable = path.join(
      serverDir,
      process.platform === 'win32' ? 'CodeGuardServer.exe' : 'CodeGuardServer'
    );
    if (!fs.existsSync(executable)) return null;
    return {
      executable,
      args: ['--restore-backup', backupPath],
      cwd: serverDir
    };
  }

  let pythonPath = process.env.CODEGUARD_PYTHON;
  if (!pythonPath) {
    pythonPath = process.platform === 'win32'
      ? path.join(projectRoot(), '.venv', 'Scripts', 'python.exe')
      : path.join(projectRoot(), '.venv', 'bin', 'python');
  }
  if (!fs.existsSync(pythonPath)) {
    pythonPath = process.platform === 'win32' ? 'python' : 'python3';
  }
  return {
    executable: pythonPath,
    args: [
      path.join(projectRoot(), 'manage.py'),
      'restaurar_backup',
      backupPath,
      '--confirm'
    ],
    cwd: projectRoot()
  };
}

function runRestoreProcess(backupPath) {
  return new Promise((resolve) => {
    const command = restoreCommand(backupPath);
    if (!command) {
      resolve({ ok: false, detail: 'No se encontró la herramienta de restauración del paquete.' });
      return;
    }

    let child;
    try {
      child = spawn(command.executable, command.args, {
        cwd: command.cwd,
        env: {
          ...process.env,
          DJANGO_SETTINGS_MODULE: app.isPackaged
            ? 'config.settings.desktop'
            : 'config.settings.development',
          CODEGUARD_DATA_DIR: dataDir(),
          PYTHONUNBUFFERED: '1'
        },
        stdio: ['ignore', 'pipe', 'pipe'],
        windowsHide: true
      });
    } catch (error) {
      resolve({ ok: false, detail: error.message });
      return;
    }

    let stderr = '';
    child.stdout.on('data', data => {
      const line = data.toString().trim();
      if (line) console.log('[Restore]', line.slice(0, 1000));
    });
    child.stderr.on('data', data => {
      stderr = (stderr + data.toString()).slice(-3000);
      console.error('[Restore ERR]', data.toString().trim().slice(0, 1000));
    });
    child.on('error', error => resolve({ ok: false, detail: error.message }));
    child.on('close', code => {
      if (code === 0) {
        resolve({ ok: true, detail: '' });
      } else {
        const detail = stderr
          .split('\n')
          .filter(Boolean)
          .slice(-4)
          .join('\n') || `La restauración terminó con código ${code}.`;
        resolve({ ok: false, detail });
      }
    });
  });
}

async function promptRestoreBackup() {
  if (restoring) return;

  const selection = await dialog.showOpenDialog(mainWindow, {
    title: 'Restaurar copia de seguridad',
    buttonLabel: 'Seleccionar copia',
    properties: ['openFile'],
    filters: [{ name: 'Copias de CodeGuard Pro', extensions: ['zip'] }]
  });
  if (selection.canceled || selection.filePaths.length === 0) return;

  const backupPath = resolveBackupPath(selection.filePaths[0]);
  if (!backupPath) {
    dialog.showErrorBox(
      'Copia no válida',
      'Selecciona un archivo .zip regular generado por CodeGuard Pro.'
    );
    return;
  }

  const confirmation = await dialog.showMessageBox(mainWindow, {
    type: 'warning',
    title: 'Restaurar copia de seguridad',
    message: 'Se reemplazarán la base de datos y los archivos multimedia actuales.',
    detail:
      'La aplicación se cerrará, restaurará la copia y volverá a iniciarse. ' +
      'Se conservará una copia de reversión del perfil anterior.',
    buttons: ['Cancelar', 'Restaurar y reiniciar'],
    defaultId: 0,
    cancelId: 0,
    noLink: true
  });
  if (confirmation.response !== 1) return;

  restoring = true;
  quitting = true;
  stopKnowledgeSync();
  stopDjango();
  // Dar tiempo a que Waitress libere la base antes de sustituirla.
  await new Promise(resolve => setTimeout(resolve, 800));

  const result = await runRestoreProcess(backupPath);
  if (result.ok) {
    await dialog.showMessageBox(mainWindow, {
      type: 'info',
      title: 'Restauración completada',
      message: 'La copia se restauró y verificó correctamente.',
      detail: 'CodeGuard Pro se reiniciará con el perfil restaurado.'
    });
  } else {
    dialog.showErrorBox(
      'No se pudo restaurar la copia',
      `${result.detail}\n\nEl perfil anterior se conserva o se revierte automáticamente. ` +
      'CodeGuard Pro se reiniciará para comprobarlo.'
    );
  }

  app.relaunch();
  app.exit(0);
}

function createSplashWindow() {
  if (splashWindow && !splashWindow.isDestroyed()) return splashWindow;
  perfMark('splash_window_create_start');
  splashWindow = new BrowserWindow({
    width: 760,
    height: 560,
    resizable: false,
    minimizable: true,
    maximizable: false,
    fullscreenable: false,
    frame: true,
    title: 'CodeGuard Pro — Iniciando',
    icon: iconPath(),
    backgroundColor: '#0f172a',
    show: true,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
      allowRunningInsecureContent: false
    }
  });
  perfMark('splash_window_created');

  splashReady = false;
  splashFrameReady = false;
  const markSplashShown = () => {
    if (!startupPerf.marks_ms.splash_window_shown) perfMark('splash_window_shown');
  };
  splashWindow.once('ready-to-show', markSplashShown);
  splashWindow.once('show', markSplashShown);

  splashWindow.webContents.on('dom-ready', () => {
    if (!splashWindow || splashWindow.isDestroyed()) return;
    if (!startupPerf.marks_ms.splash_dom_ready) perfMark('splash_dom_ready');
  });
  splashWindow.webContents.on('did-finish-load', () => {
    if (!splashWindow || splashWindow.isDestroyed()) return;
    const currentUrl = splashWindow.webContents.getURL();
    const isSplashContent = currentUrl.includes('splash.html') || currentUrl.startsWith('data:text/html');
    if (!isSplashContent) return;
    if (!startupPerf.marks_ms.splash_document_loaded) perfMark('splash_document_loaded', { splash_url: currentUrl.slice(0, 40) });
    splashReady = true;
    // Enviar estado actual al splash (buffer de eventos previos a la suscripción).
    const snapshot = startupProgress.snapshot();
    splashWindow.webContents.send('startup-progress', snapshot);
    emitStartupProgress({ phase: 'electron', status: 'done', task: 'Preparando servicios locales…', detail: 'Pantalla de carga lista.' });
    if (lastBootMessage) updateSplash(lastBootMessage, startupState.detail);
    // Frame del renderer listo (rAF x2). No es prueba de pintado físico en pantalla.
    splashWindow.webContents.executeJavaScript(
      'new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))',
      true
    ).then(() => {
      if (!splashWindow || splashWindow.isDestroyed()) return;
      splashFrameReady = true;
      if (!startupPerf.marks_ms.splash_renderer_frame_ready) perfMark('splash_renderer_frame_ready');
      // Alias legacy documentado: frame renderer listo, no pintado físico garantizado.
      if (!startupPerf.marks_ms.splash_first_paint) perfMark('splash_first_paint', { verified: 'renderer_frame_only' });
      if (startupPerf.marks_ms.app_interactive || startupPerf.marks_ms.app_interactive_fallback) closeSplashWindow();
    }).catch((err) => {
      if (!startupPerf.marks_ms.splash_renderer_frame_check_failed) {
        perfMark('splash_renderer_frame_check_failed', { error: err && err.message ? err.message : String(err) });
      }
      // No marcar first_paint. Permitir cierre eventual por seguridad sin afirmar pintado.
      setTimeout(() => {
        if (splashWindow && !splashWindow.isDestroyed() && splashReady && !splashFrameReady) {
          splashFrameReady = true;
          if (!startupPerf.marks_ms.splash_renderer_frame_ready_fallback) perfMark('splash_renderer_frame_ready_fallback');
          if (startupPerf.marks_ms.app_interactive || startupPerf.marks_ms.app_interactive_fallback) closeSplashWindow();
        }
      }, 3000);
    });
  });
  splashWindow.webContents.on('did-fail-load', (_event, code, desc, validatedURL, isMainFrame) => {
    if (!isMainFrame) return;
    console.error('[Splash] did-fail-load', { code, desc, validatedURL });
    perfMark('splash_did_fail_load', { code, desc });
    // No cerrar aquí: loadFile() maneja reintento/recuperación para evitar cerrar durante carga.
  });
  splashWindow.webContents.on('render-process-gone', (_event, details) => {
    console.error('[Splash] render-process-gone', details);
    if (!mainWindow || mainWindow.isDestroyed()) { try { createMainWindow(); } catch (_e) {} }
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.show();
    closeSplashWindow(true);
  });
  splashWindow.on('closed', () => {
    splashWindow = null;
    splashReady = false;
  });

  perfMark('splash_load_start');
  emitStartupProgress({ phase: 'electron', status: 'active', task: 'Inicializando el entorno de escritorio…', detail: 'Cargando la pantalla de inicio.' });

  const splashPath = path.join(__dirname, 'splash.html');
  const loadSplashDataUrl = () => {
    try {
      const html = fs.readFileSync(splashPath, 'utf8');
      return 'data:text/html;charset=utf-8,' + encodeURIComponent(html);
    } catch (_e) {
      return null;
    }
  };
  const attemptSplashLoad = (attempt = 1) => {
    if (!splashWindow || splashWindow.isDestroyed()) return;
    // Preferir data URL: más fiable dentro de AppImage/asar y evita problemas de file://.
    const dataUrl = loadSplashDataUrl();
    const loadPromise = dataUrl
      ? splashWindow.loadURL(dataUrl)
      : splashWindow.loadFile(splashPath);
    loadPromise.then(() => {
      if (!startupPerf.marks_ms.splash_loadfile_resolved) perfMark('splash_loadfile_resolved', { attempt, via: dataUrl ? 'data-url' : 'file' });
    }).catch((err) => {
      console.error(`[Splash] load failed (attempt ${attempt}):`, err);
      perfMark('splash_load_failed', { attempt, error: err && err.message ? err.message : String(err) });
      if (attempt < 2 && splashWindow && !splashWindow.isDestroyed()) {
        setTimeout(() => attemptSplashLoad(attempt + 1), 250);
        return;
      }
      // Último intento con loadFile si data URL falló.
      if (dataUrl && splashWindow && !splashWindow.isDestroyed()) {
        splashWindow.loadFile(splashPath).then(() => {
          if (!startupPerf.marks_ms.splash_loadfile_resolved) perfMark('splash_loadfile_resolved', { attempt: attempt + 1, via: 'file-fallback' });
        }).catch(() => {
          if (!mainWindow || mainWindow.isDestroyed()) { try { createMainWindow(); } catch (_e) {} }
          if (mainWindow && !mainWindow.isDestroyed()) mainWindow.show();
          closeSplashWindow(true);
        });
        return;
      }
      if (!mainWindow || mainWindow.isDestroyed()) { try { createMainWindow(); } catch (_e) {} }
      if (mainWindow && !mainWindow.isDestroyed()) mainWindow.show();
      closeSplashWindow(true);
    });
  };
  attemptSplashLoad(1);
  // Seguridad: si el splash no termina de cargar, no dejar al usuario sin feedback.
  setTimeout(() => {
    if (!splashWindow || splashWindow.isDestroyed()) return;
    if (splashReady) return;
    console.error('[Splash] timeout esperando carga del splash');
    perfMark('splash_load_timeout');
    if (!mainWindow || mainWindow.isDestroyed()) { try { createMainWindow(); } catch (_e) {} }
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.show();
    closeSplashWindow(true);
  }, 15000);
  return splashWindow;
}

function closeSplashWindow(force = false) {
  if (!splashWindow || splashWindow.isDestroyed()) return;
  // Nunca cancelar loadFile() antes de que el splash haya terminado de cargar
  // y el frame del renderer esté listo. ERR_FAILED (-2) podía ser consecuencia del cierre prematuro.
  // Si el check de frame falló, permitir cierre solo cuando app_interactive o force.
  if (!force && !splashReady) return;
  if (!force && !splashFrameReady && !startupPerf.marks_ms.app_interactive && !startupPerf.marks_ms.app_interactive_fallback) return;
  try { splashWindow.close(); } catch (_e) {}
  splashWindow = null;
  splashReady = false;
  splashFrameReady = false;
}

function createMainWindow() {
  if (mainWindow && !mainWindow.isDestroyed()) return mainWindow;
  perfMark('window_create_start');
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1024,
    minHeight: 720,
    title: 'CodeGuard Pro',
    icon: iconPath(),
    backgroundColor: '#0f172a',
    show: false,
    autoHideMenuBar: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
      allowRunningInsecureContent: false
    }
  });
  perfMark('window_created');

  mainWindow.webContents.on('did-finish-load', () => {
    if (!mainWindow || mainWindow.isDestroyed()) return;
    const currentUrl = mainWindow.webContents.getURL();
    if (currentUrl.includes('splash.html')) return;
    if (!startupPerf.marks_ms.main_did_finish_load) {
      perfMark('document_loaded', { main_url: currentUrl });
      perfMark('main_did_finish_load', { main_url: currentUrl });
      emitStartupProgress({ phase: 'ui', status: 'active', task: 'Cargando la interfaz…', detail: 'Finalizando la carga de la interfaz.' });
      // Frame del renderer principal listo (rAF x2, no prueba de pintado físico).
      mainWindow.webContents.executeJavaScript(
        'new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))',
        true
      ).then(() => {
        if (!startupPerf.marks_ms.main_renderer_frame_ready) perfMark('main_renderer_frame_ready');
        if (!startupPerf.marks_ms.renderer_first_paint) perfMark('renderer_first_paint', { verified: 'renderer_frame_only' });
      }).catch(() => {});
      // Fallback de recuperación: no bloquear al usuario, pero sin afirmar interactividad verificada.
      setTimeout(() => {
        if (startupPerf.marks_ms.app_interactive || startupPerf.marks_ms.app_interactive_fallback) return;
        if (!mainWindow || mainWindow.isDestroyed()) return;
        console.warn('[Startup] Fallback: señal app-interactive verificada no recibida; recuperación controlada.');
        if (!startupPerf.marks_ms.main_renderer_frame_ready) perfMark('main_renderer_frame_ready', { source: 'interactive-signal' });
  if (!startupPerf.marks_ms.renderer_first_paint) perfMark('renderer_first_paint', { verified: 'renderer_frame_only' });
        perfMark('app_interactive_fallback', { source: 'main-timeout' });
        emitStartupProgress({
          phase: 'ui',
          status: 'active',
          task: 'Aplicación visible (verificación pendiente)',
          detail: 'No se confirmó inicialización completa; se mostró por recuperación controlada.',
        });
        writeStartupPerf({ usable: false, interactive_source: 'main-timeout', verified: false });
        mainWindow.show();
        mainWindow.setFullScreen(true);
        closeSplashWindow();
      }, 30000);
    }
  });
  mainWindow.webContents.on('dom-ready', () => {
    if (!mainWindow || mainWindow.isDestroyed()) return;
    const currentUrl = mainWindow.webContents.getURL();
    if (!currentUrl.includes('splash.html') && !startupPerf.marks_ms.main_dom_ready) {
      perfMark('main_dom_ready');
    }
  });
  mainWindow.webContents.on('did-fail-load', (_event, code, desc, validatedURL, isMainFrame) => {
    if (!isMainFrame) return;
    console.error('[Main] did-fail-load', { code, desc, validatedURL });
    perfMark('main_did_fail_load', { code, desc, validatedURL });
    emitStartupProgress({ phase: 'ui', status: 'error', task: 'Error al cargar la interfaz', detail: desc || 'Fallo de carga', error: String(desc || code) });
  });
  mainWindow.webContents.on('render-process-gone', (_event, details) => {
    console.error('[Main] render-process-gone', details);
    perfMark('main_render_process_gone', details || {});
    emitStartupProgress({ phase: 'ui', status: 'error', task: 'Error en la interfaz', detail: 'El proceso de renderizado se detuvo inesperadamente.', error: String(details && details.reason || 'render-process-gone') });
  });

  mainWindow.once('ready-to-show', () => {
    perfMark('window_ready_to_show');
  });

  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));

  mainWindow.webContents.on('will-navigate', (event, url) => {
    const allowed = djangoPort
      ? url.startsWith(`http://${DJANGO_HOST}:${djangoPort}/`)
      : false;
    if (!allowed) {
      event.preventDefault();
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  buildMenu();
  return mainWindow;
}

function buildMenu() {
  const themeItems = THEMES.map(([id, label]) => ({
    label,
    click: () => sendTheme(id)
  }));

  const template = [
    {
      label: 'CodeGuard Pro',
      submenu: [
        { label: 'Acerca de', click: showAbout },
        { type: 'separator' },
        { label: 'Abrir carpeta de datos', click: () => shell.openPath(dataDir()) },
        { label: 'Comprobar actualizaciones de conocimiento', click: () => startKnowledgeSync(true) },
        { type: 'separator' },
        { label: 'Restaurar copia de seguridad…', click: () => promptRestoreBackup() },
        { type: 'separator' },
        { label: 'Salir', accelerator: 'CmdOrCtrl+Q', click: () => app.quit() }
      ]
    },
    {
      label: 'Editar',
      submenu: [
        { label: 'Deshacer', accelerator: 'CmdOrCtrl+Z', role: 'undo' },
        { label: 'Rehacer', accelerator: 'Shift+CmdOrCtrl+Z', role: 'redo' },
        { type: 'separator' },
        { label: 'Cortar', accelerator: 'CmdOrCtrl+X', role: 'cut' },
        { label: 'Copiar', accelerator: 'CmdOrCtrl+C', role: 'copy' },
        { label: 'Pegar', accelerator: 'CmdOrCtrl+V', role: 'paste' },
        { label: 'Seleccionar todo', accelerator: 'CmdOrCtrl+A', role: 'selectAll' }
      ]
    },
    {
      label: 'Ver',
      submenu: [
        { label: 'Recargar', accelerator: 'CmdOrCtrl+R', click: () => mainWindow && mainWindow.reload() },
        { label: 'Herramientas de desarrollador', accelerator: 'F12', click: () => mainWindow && mainWindow.webContents.toggleDevTools() },
        { type: 'separator' },
        { label: 'Tema', submenu: themeItems }
      ]
    },
    {
      label: 'Ayuda',
      submenu: [
        { label: 'Documentación local', click: showDocs },
        { label: 'Información de versión', click: showVersion }
      ]
    }
  ];

  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

function sendTheme(theme) {
  if (!THEME_IDS.includes(theme)) return false;
  if (!persistTheme(theme)) return false;
  if (mainWindow) {
    mainWindow.webContents.send('theme-changed', theme);
  }
  return true;
}

function showAbout() {
  dialog.showMessageBox(mainWindow, {
    type: 'info',
    title: 'Acerca de CodeGuard Pro',
    message: 'CodeGuard Pro',
    detail:
      'Plataforma educativa personal, offline-first.\n' +
      'Arquitectura: Electron + Django API local.\n' +
      `Versión: ${app.getVersion()}\n\n` +
      'Servidor local en 127.0.0.1 · Sin telemetría\n' +
      '© 2026 CodeGuard Pro'
  });
}

function showDocs() {
  const root = app.isPackaged ? process.resourcesPath : projectRoot();
  dialog.showMessageBox(mainWindow, {
    type: 'info',
    title: 'Documentación local',
    message: 'Documentación de CodeGuard Pro',
    detail:
      'La documentación incluida con la aplicación es:\n\n' +
      '• README.md — instalación, ejecución, backups y empaquetado.\n' +
      '• README_WINDOWS.md — guía específica de Windows.\n\n' +
      'La documentación técnica extendida (arquitectura, ADRs, seguridad, ' +
      'modelo de datos e informes QA) se mantiene en la rama documentation ' +
      'del repositorio oficial.\n\n' +
      `Carpeta de referencia: ${root}`
  });
}

function showVersion() {
  dialog.showMessageBox(mainWindow, {
    type: 'info',
    title: 'Información de versión',
    message: `CodeGuard Pro ${app.getVersion()}`,
    detail:
      `Electron: ${process.versions.electron}\n` +
      `Chromium: ${process.versions.chrome}\n` +
      `Node.js: ${process.versions.node}\n` +
      `Plataforma: ${process.platform} ${process.arch}\n\n` +
      'Aplicación local, sin telemetría. La consulta de conocimiento es opcional y no transmite datos del estudiante.'
  });
}

// Los canales IPC solo aceptan mensajes del documento local servido por Django.
function isTrustedIpcEvent(event) {
  return isTrustedIpcSender(event, DJANGO_HOST, djangoPort);
}

// IPC: el renderer solicita cambiar el tema; el proceso principal lo persiste
// en el perfil (fuera del origen HTTP, cuyo puerto cambia en cada arranque) y
// lo difunde a la ventana.
function handleSetTheme(event, theme) {
  if (!isTrustedIpcEvent(event)) return false;
  return sendTheme(theme);
}

ipcMain.on('set-theme', (event, theme) => {
  handleSetTheme(event, theme);
});
ipcMain.handle('set-theme', (event, theme) => handleSetTheme(event, theme));

// IPC: recupera el tema persistido del perfil para aplicarlo antes de pintar.
ipcMain.handle('get-theme', event => {
  if (!isTrustedIpcEvent(event)) return 'light';
  return storedTheme();
});

// IPC: notificaciones nativas del sistema. El icono siempre es local y
// los textos tienen límites para evitar abuso del canal privilegiado.
ipcMain.on('show-notification', (event, options = {}) => {
  if (!isTrustedIpcEvent(event) || !Notification.isSupported()) return;
  if (!options || typeof options !== 'object' || Array.isArray(options)) return;

  const title = typeof options.title === 'string'
    ? options.title.slice(0, 120)
    : 'CodeGuard Pro';
  const body = typeof options.body === 'string'
    ? options.body.slice(0, 1000)
    : '';

  const notification = new Notification({
    title: title || 'CodeGuard Pro',
    body,
    icon: iconPath()
  });
  notification.show();
});

// IPC: estado de sincronización; solo se acepta desde la ventana local de CodeGuard.
ipcMain.handle('get-knowledge-sync-status', event => {
  if (!isTrustedIpcEvent(event)) {
    throw new Error('Origen IPC no autorizado.');
  }
  return syncStatus;
});

ipcMain.handle('check-knowledge-updates', event => {
  if (!isTrustedIpcEvent(event)) {
    throw new Error('Origen IPC no autorizado.');
  }
  startKnowledgeSync(true);
  return syncStatus;
});

// IPC: señal de interactividad desde el renderer principal.
ipcMain.on('app-interactive-signal', (event, payload = {}) => {
  const trusted = isTrustedIpcEvent(event);
  const senderIsMain = !!(mainWindow && !mainWindow.isDestroyed() && event.sender === mainWindow.webContents);
  const { source, verified } = classifyInteractiveSignal(payload);
  const decision = shouldAcceptInteractiveSignal({
    trusted,
    senderIsMain,
    alreadyInteractive: !!startupPerf.marks_ms.app_interactive,
    alreadyFallback: !!startupPerf.marks_ms.app_interactive_fallback,
    verified,
  });
  if (!decision.ok) {
    perfMark('app_interactive_signal_rejected', { reason: decision.reason, source, verified });
    return;
  }

  perfMark('app_interactive_signal_received', { source, verified, upgrade: !!decision.upgrade });

  if (!verified) {
    // Fallback: mostrar para no bloquear al usuario, pero sin declarar usable/100%.
    console.warn(`[Startup] Señal interactiva no verificada (source=${source}). Se usa recuperación controlada.`);
    perfMark('app_interactive_fallback', { source });
    emitStartupProgress({
      phase: 'ui',
      status: 'active',
      task: 'Aplicación visible (verificación pendiente)',
      detail: 'No se confirmó inicialización completa; se mostró por recuperación controlada.',
    });
    writeStartupPerf({ usable: false, interactive_source: source, verified: false });
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.show();
      mainWindow.setFullScreen(true);
    }
    closeSplashWindow();
    return;
  }

  if (decision.upgrade) {
    perfMark('app_interactive_upgraded_from_fallback', { source });
  }
  if (!startupPerf.marks_ms.main_renderer_frame_ready) perfMark('main_renderer_frame_ready', { source: 'interactive-signal' });
  if (!startupPerf.marks_ms.renderer_first_paint) perfMark('renderer_first_paint', { verified: 'renderer_frame_only' });
  perfMark('app_interactive', { source });
  emitStartupProgress({ phase: 'ui', status: 'done', task: 'Aplicación lista', detail: 'CodeGuard Pro está listo para usarse.', interactive: true });
  writeStartupPerf({ usable: true, interactive_source: source, verified: true, upgraded_from_fallback: !!decision.upgrade });
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.show();
    mainWindow.setFullScreen(true);
  }
  closeSplashWindow();
});

// IPC: abre un recurso externo HTTPS (video o fuente) en el navegador del sistema.
ipcMain.handle('open-external', async (event, url) => {
  if (!isTrustedIpcEvent(event)) {
    throw new Error('Origen IPC no autorizado.');
  }
  if (!isAllowedExternalUrl(url)) {
    throw new Error('Enlace externo no permitido.');
  }
  await shell.openExternal(url);
  return true;
});

// IPC: información del sistema (sin datos sensibles).
ipcMain.handle('get-system-info', async event => {
  if (!isTrustedIpcEvent(event)) {
    throw new Error('Origen IPC no autorizado.');
  }
  return {
    platform: os.platform(),
    arch: os.arch(),
    totalmem: os.totalmem(),
    freemem: os.freemem(),
    hostname: os.hostname()
  };
});

// IPC: seleccionar carpeta para backup/restauración.
ipcMain.handle('select-folder', async event => {
  if (!isTrustedIpcEvent(event)) {
    throw new Error('Origen IPC no autorizado.');
  }
  return dialog.showOpenDialog(mainWindow, {
    properties: ['openDirectory', 'createDirectory']
  });
});

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(async () => {
    perfMark('electron_app_ready');
    emitStartupProgress({ phase: 'electron', status: 'active', task: 'Entorno de escritorio listo…', detail: 'Creando la ventana principal.' });
    startupStartedAt = Date.now();
    if (process.platform === 'win32') {
      app.setAppUserModelId('com.codeguard.pro');
    }
    const dataDirSource = process.env.CODEGUARD_DATA_DIR
      ? 'env:CODEGUARD_DATA_DIR'
      : (app.isPackaged ? 'app.getPath(userData)' : 'project:data');
    console.log(`[Config] data_dir_source=${dataDirSource}`);

    createSplashWindow();

    const loadMainWithRetry = async (url, attempt = 1) => {
      if (!mainWindow || mainWindow.isDestroyed()) throw new Error('Ventana principal no disponible');
      updateSplash('Cargando la interfaz…', 'Aplicando preferencias del perfil.', { phase: 'ui', status: 'active' });
      perfMark(attempt === 1 ? 'main_load_start' : `main_load_retry_${attempt}`, { main_url: url, attempt });
      try {
        await mainWindow.loadURL(url);
        perfMark('main_load_resolved', { attempt });
        return true;
      } catch (err) {
        const detail = err && err.message ? err.message : String(err);
        perfMark('main_load_failed', { attempt, detail, main_url: url });
        console.error(`[Startup] main load failed (attempt ${attempt}):`, detail);
        if (attempt < 2 && !quitting) {
          await new Promise(r => setTimeout(r, 1500));
          if (mainWindow && !mainWindow.isDestroyed()) return loadMainWithRetry(url, attempt + 1);
        }
        throw err;
      }
    };

    try {
      const url = await startDjango();
      if (!mainWindow || mainWindow.isDestroyed()) createMainWindow();
      await loadMainWithRetry(url, 1);
      console.log(`[Startup] Carga principal iniciada en ${Date.now() - startupStartedAt} ms.`);
      scheduleKnowledgeSync();
    } catch (error) {
      console.error('No se pudo iniciar la aplicación:', error);
      const detalleError = lastDjangoError
        ? `\n\nÚltimo error del servidor:\n${lastDjangoError}`
        : '';
      const mensaje = `${error.message}${detalleError}`;
      perfMark('startup_failed', { message: (error.message || '').slice(0, 300) });
      writeStartupPerf({ usable: false, failed: true, error: (error.message || '').slice(0, 300) });
      emitStartupProgress({ task: 'No se pudo iniciar CodeGuard Pro', detail: error.message || '', error: mensaje.slice(0, 500), phase: 'services', status: 'error' });
      updateSplash('No se pudo iniciar CodeGuard Pro', error.message || '', { phase: 'services', status: 'error' });
      if (mainWindow && !mainWindow.isDestroyed()) {
        try { mainWindow.show(); } catch (_e) {}
      }
      dialog.showErrorBox(
        'No se pudo iniciar CodeGuard Pro',
        `${mensaje}\n\nRevisa los registros en:\n${path.join(dataDir(), 'logs')}`
      );
      quitting = true;
      stopDjango();
      app.quit();
    }

    app.on('activate', () => {
      if (BrowserWindow.getAllWindows().length === 0) {
        createSplashWindow();
        createMainWindow();
      }
    });
  });
}

app.on('window-all-closed', () => {
  stopKnowledgeSync();
  stopDjango();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  quitting = true;
  stopKnowledgeSync();
  stopDjango();
});

process.on('exit', () => {
  if (!quitting) stopDjango();
});

process.on('uncaughtException', (error) => {
  console.error('Error no capturado:', error);
  dialog.showErrorBox('Error inesperado', error.message || 'Ocurrió un error inesperado.');
});
