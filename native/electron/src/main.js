'use strict';

const { app, BrowserWindow, dialog, shell } = require('electron');
const { existsSync } = require('node:fs');
const path = require('node:path');
const { readBuild, startBackend } = require('./backend-process');
const { createUrlPolicy } = require('./url-policy');

let backend = null;
let mainWindow = null;
let quitting = false;

function backendOptions() {
  const desktop = path.resolve(__dirname, '..', '..', '..', 'desktop');
  const directory = app.isPackaged
    ? path.join(process.resourcesPath, 'backend')
    : path.join(desktop, 'dist', 'atmosfera-backend');
  const executable = path.join(directory, 'atmosfera-backend.exe');
  const build = readBuild(directory);
  if (build.version !== app.getVersion()) throw new Error('Версии клиента и сервера CRM не совпадают.');
  const env = { ...process.env };
  if (!env.ATMOSFERA_DESKTOP_ROOT && !env.PORTABLE_EXECUTABLE_DIR && !env.PORTABLE_EXECUTABLE_FILE) {
    // Сохраняем старое расположение при обновлении локальной разработки.
    const legacy = path.join(desktop, 'build', 'atmosfera-backend');
    const hasOldData = existsSync(path.join(legacy, 'data')) || existsSync(path.join(legacy, '.env'));
    env.ATMOSFERA_DESKTOP_ROOT = app.isPackaged ? directory : hasOldData ? legacy : desktop;
  }
  return { executable, directory, build, env, onExit(code) {
    if (quitting) return;
    dialog.showErrorBox('Atmosfera CRM', `Локальный сервер остановлен (код ${code}). Перезапустите приложение.`);
    app.quit();
  } };
}

async function createWindow(port) {
  const urlPolicy = createUrlPolicy(port);
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 860,
    minWidth: 375,
    minHeight: 600,
    title: 'Atmosfera CRM',
    icon: path.join(__dirname, '..', 'icon.ico'),
    backgroundColor: '#0b1220',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
  });



  // Popups never get an Electron renderer. Safe external links go to the OS.
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (urlPolicy.isExternal(url)) {
      void shell.openExternal(url);
    }
    return { action: 'deny' };
  });

  // Keep the application renderer pinned to the exact local backend origins.
  mainWindow.webContents.on('will-navigate', (event, url) => {
    if (!urlPolicy.isInternal(url)) {
      event.preventDefault();
      if (urlPolicy.isExternal(url)) {
        void shell.openExternal(url);
      }
    }
  });

  // Cancel cross-origin top-level requests, including redirect targets.
  mainWindow.webContents.session.webRequest.onBeforeRequest(
    { urls: ['http://*/*', 'https://*/*'] },
    (details, callback) => {
      const isThisWindow = details.webContentsId === mainWindow?.webContents.id;
      const cancel = isThisWindow && details.resourceType === 'mainFrame' && !urlPolicy.isInternal(details.url);
      callback({ cancel });
    }
  );

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
  await mainWindow.loadURL(`http://127.0.0.1:${port}/`);
}

app.whenReady().then(async () => {
  try {
    backend = startBackend(backendOptions());
    const port = await backend.ready;
    if (!quitting) await createWindow(port);
  } catch (error) {
    if (!quitting) dialog.showErrorBox('Не удалось открыть Atmosfera CRM', error.message);
    app.quit();
  }
});

app.on('window-all-closed', () => app.quit());

app.on('before-quit', event => {
  if (!backend) return;
  event.preventDefault();
  if (quitting) return;
  quitting = true;
  backend.stop().finally(() => {
    backend = null;
    app.quit();
  });
});
