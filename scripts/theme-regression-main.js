'use strict';

const { app, BrowserWindow, ipcMain } = require('electron');
const fs = require('fs');
const http = require('http');
const path = require('path');

const { isTrustedIpcSender } = require('../electron/ipc-security');
const { FILE_NAME, readTheme, writeTheme, resolveDataDir } = require('../electron/theme-preference');

const THEMES = ['light', 'dark', 'high-contrast', 'retro-pixel', 'cyberpunk', 'fantasy', 'sci-fi', 'warrior', 'mage', 'rogue', 'paladin', 'dark-mage'];
const HOST = '127.0.0.1';
let server;
let port;
let mainWindow;

function dataDir() {
  const dir = resolveDataDir({
    envDataDir: process.env.CODEGUARD_DATA_DIR,
    isPackaged: app.isPackaged,
    userDataDir: app.getPath('userData'),
    projectDataDir: path.join(__dirname, '..', 'data'),
  });
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function themePreferencePath() {
  return path.join(dataDir(), FILE_NAME);
}

function storedTheme() {
  return readTheme(themePreferencePath(), THEMES);
}

function persistTheme(theme) {
  if (!THEMES.includes(theme)) return false;
  try {
    writeTheme(themePreferencePath(), theme, THEMES);
    return true;
  } catch (error) {
    console.error('[Theme] persist error:', error.message);
    return false;
  }
}

function sendTheme(theme) {
  if (!THEMES.includes(theme)) return false;
  if (!persistTheme(theme)) return false;
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('theme-changed', theme);
  }
  return true;
}

function isTrustedIpcEvent(event) {
  return isTrustedIpcSender(event, HOST, port);
}

function handleSetTheme(event, theme) {
  if (!isTrustedIpcEvent(event)) return false;
  return sendTheme(theme);
}

ipcMain.handle('set-theme', (event, theme) => handleSetTheme(event, theme));
ipcMain.handle('get-theme', (event) => {
  if (!isTrustedIpcEvent(event)) return 'light';
  return storedTheme();
});

function startServer() {
  return new Promise((resolve, reject) => {
    server = http.createServer((req, res) => {
      const theme = storedTheme();
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(`<!doctype html><html data-theme="${theme}"><head><meta charset="utf-8"><title>Theme Regression</title></head><body>ok</body></html>`);
    });
    server.listen(0, HOST, () => {
      port = server.address().port;
      resolve(port);
    });
    server.on('error', reject);
  });
}

app.whenReady().then(async () => {
  const p = await startServer();
  console.log(`[Config] data_dir_source=${process.env.CODEGUARD_DATA_DIR ? 'env:CODEGUARD_DATA_DIR' : 'default'}`);
  console.log(`[Config] data_dir=${dataDir()}`);
  console.log(`[Config] theme_path=${themePreferencePath()}`);
  console.log(`[Server] http://${HOST}:${p}/`);
  mainWindow = new BrowserWindow({
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'theme-regression-preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });
  await mainWindow.loadURL(`http://${HOST}:${p}/`);
  console.log('[Ready] loaded');
});

app.on('window-all-closed', () => {
  if (server) server.close();
  app.quit();
});
