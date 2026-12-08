const { app, BrowserWindow, dialog, Menu, shell } = require('electron');
const { appendFileSync, readFileSync } = require('node:fs');
const path = require('node:path');

const name = '新型配电系统恢复智能体';
const root = path.resolve(__dirname, '../../../..');
const mode = process.argv.includes('--restoration-offline') ? 'offline' : 'source';
const portRange = mode === 'offline' ? [8931, 8945] : [8911, 8925];
const urlFile = path.join(root, 'var', mode === 'offline' ? 'last-url-offline.txt' : 'last-url.txt');
const icon = path.join(root, 'apps', 'desktop', 'renderer', 'assets', 'restore-icon.ico');
let window;

app.setName(name);
app.setAppUserModelId('cn.distribution.restoration.agent');
app.setPath('userData', path.join(root, 'var', 'desktop-profile-' + mode));

function loadTarget() {
  const target = new URL(readFileSync(urlFile, 'utf8').trim());
  const port = Number(target.port);
  if (target.protocol !== 'http:' || target.hostname !== '127.0.0.1' ||
      port < portRange[0] || port > portRange[1] || target.username || target.password ||
      target.pathname !== '/' || !target.searchParams.has('token')) {
    throw new Error('找不到恢复智能体的本地服务地址。');
  }
  return target;
}

function showWindow() {
  if (!window) return;
  if (window.isMinimized()) window.restore();
  window.show();
  window.focus();
}

function newChat() {
  showWindow();
  for (const type of ['keyDown', 'keyUp']) {
    window?.webContents.sendInputEvent({ type, keyCode: 'N', modifiers: ['control', 'alt'] });
  }
}

function setMenu() {
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: '文件', submenu: [
      { label: '新会话', accelerator: 'Ctrl+N', click: newChat },
      { type: 'separator' },
      { label: '关闭窗口', role: 'close' },
    ] },
    { label: '编辑', submenu: [
      { label: '撤销', role: 'undo' }, { label: '重做', role: 'redo' },
      { type: 'separator' },
      { label: '剪切', role: 'cut' }, { label: '复制', role: 'copy' },
      { label: '粘贴', role: 'paste' }, { label: '全选', role: 'selectAll' },
    ] },
    { label: '视图', submenu: [
      { label: '重新加载', role: 'reload' },
      { label: '恢复缩放', role: 'resetZoom' }, { label: '放大', role: 'zoomIn' },
      { label: '缩小', role: 'zoomOut' }, { label: '切换全屏', role: 'togglefullscreen' },
    ] },
    { label: '帮助', submenu: [
      { label: '关于恢复智能体', click: () => {
        void dialog.showMessageBox(window, { title: name, message: name,
          detail: mode === 'offline' ? '离线版 · 本地模型' : '源码版 · 本机恢复分析服务' });
      } },
    ] },
  ]));
}

async function open() {
  const target = loadTarget();
  setMenu();
  window = new BrowserWindow({
    width: 1426, height: 953, minWidth: 880, minHeight: 640, show: false,
    title: name, icon, backgroundColor: '#171819',
    webPreferences: { sandbox: true, contextIsolation: true, nodeIntegration: false },
  });
  const logError = message => {
    const safeText = String(message).replace(/([?&]token=)[A-Za-z0-9_-]+/g, '$1[redacted]');
    appendFileSync(path.join(root, 'var', 'desktop-' + mode + '.log'), new Date().toISOString() + ' ' + safeText.slice(0, 1200) + '\n');
  };
  window.webContents.on('console-message', (_event, level, message) => {
    if (level >= 2) logError(message);
  });
  window.webContents.on('render-process-gone', (_event, details) => logError(details.reason));
  window.on('page-title-updated', event => event.preventDefault());
  window.on('closed', () => { window = undefined; });
  window.webContents.setWindowOpenHandler(({ url }) => {
    const target = new URL(url);
    if (target.protocol === 'https:' && !target.username && !target.password) {
      void shell.openExternal(target.href).catch(() => {});
    }
    return { action: 'deny' };
  });
  window.webContents.on('will-navigate', (event, nextUrl) => {
    if (new URL(nextUrl).origin !== target.origin) event.preventDefault();
  });
  window.webContents.session.setPermissionRequestHandler((_contents, _permission, callback) => callback(false));
  window.once('ready-to-show', () => window?.show());
  await window.loadURL(target.href);
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', showWindow);
  app.on('window-all-closed', () => app.quit());
  app.whenReady().then(open).catch(() => {
    dialog.showErrorBox(name, '无法打开本地分析服务，请从桌面快捷方式重新启动。');
    app.exit(1);
  });
}
