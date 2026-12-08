// 新型配电系统恢复智能体 · Electron 主进程
// 职责：拉起 DSH（web facade，专用 profile），拿到带 token 的地址，
// 在无边框的自有窗口里加载；关窗即停服务。
const { app, BrowserWindow, Menu, shell } = require('electron')
const { spawn } = require('node:child_process')
const path = require('node:path')
const fs = require('node:fs')

const DSH_ROOT = process.env.RS_DSH_ROOT ||
  'C:\\Users\\Chen\\Desktop\\配网承载力智能体\\配网承载力智能体Agent\\deepseek-harness'
const PATCH = path.join(__dirname, '..', 'config', 'ui.patch.yml')
const ICON = path.join(__dirname, '..', 'assets', 'icon.png')
const NODE = process.env.RS_NODE || 'C:\\Program Files\\nodejs\\node.exe'

let server = null
let win = null

function startServer() {
  const args = [
    path.join(DSH_ROOT, 'apps', 'cli', 'lib', 'bin.js'),
    '--profile', 'restore',
    '--patch', PATCH,
    '--no-open', '--port', '0',
  ]
  server = spawn(NODE, args, {
    cwd: DSH_ROOT,
    env: { ...process.env, RS_PROJECT: path.join(__dirname, '..', '..'), PYTHONIOENCODING: 'utf-8' },
    windowsHide: true,
    stdio: ['ignore', 'pipe', 'pipe'],
  })
  return new Promise((resolve, reject) => {
    let buf = ''
    const timer = setTimeout(() => reject(new Error('DSH 启动超时')), 90000)
    const onData = (d) => {
      buf += d.toString()
      const m = buf.match(/http:\/\/127\.0\.0\.1:\d+\/\?token=[\w-]+/)
      if (m) { clearTimeout(timer); resolve(m[0]) }
    }
    server.stdout.on('data', onData)
    server.stderr.on('data', onData)
    server.on('exit', (code) => { clearTimeout(timer); reject(new Error('DSH 退出：' + code)) })
  })
}

async function createWindow() {
  win = new BrowserWindow({
    width: 1440, height: 920,
    minWidth: 1100, minHeight: 700,
    title: '新型配电系统恢复智能体',
    backgroundColor: '#0d0e10',
    icon: fs.existsSync(ICON) ? ICON : undefined,
    autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, nodeIntegration: false },
  })
  Menu.setApplicationMenu(null)
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' } })

  win.webContents.on('did-fail-load', () => {
    win.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(
      '<body style="background:#0d0e10;color:#e8eaed;font-family:Microsoft YaHei UI;padding:40px">' +
      '<h2>DSH 服务未就绪</h2><p>请检查 RS_DSH_ROOT 与 node 路径。</p></body>'))
  })

  try {
    const url = await startServer()
    await win.loadURL(url)
  } catch (err) {
    win.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(
      '<body style="background:#0d0e10;color:#e8eaed;font-family:Microsoft YaHei UI;padding:40px">' +
      '<h2>启动失败</h2><pre>' + String(err.message) + '</pre></body>'))
  }
}

app.whenReady().then(createWindow)
app.on('window-all-closed', () => {
  if (server) { try { server.kill() } catch (_) {} }
  app.quit()
})
app.on('before-quit', () => { if (server) { try { server.kill() } catch (_) {} } })
