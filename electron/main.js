const { app, BrowserWindow, ipcMain, shell } = require('electron');
const { execFile } = require('child_process');
const path = require('path');
const os = require('os');

const ENV = { ...process.env, PATH: ['/opt/homebrew/bin', '/usr/local/bin', '/Applications/Docker.app/Contents/Resources/bin', process.env.PATH || '/usr/bin:/bin'].join(':') };

const run = (file, args) => new Promise(res =>
  execFile(file, args, { env: ENV, cwd: os.homedir(), timeout: 120000, maxBuffer: 1 << 24 }, (e, out, err) =>
    res({ out: String(out || ''), err: String(err || (e && typeof e.code !== 'number' ? e.message : '')), code: e ? (typeof e.code === 'number' ? e.code : 127) : 0 })));

ipcMain.handle('run', (_, c) => run('/bin/zsh', ['-lc', String(c)]));
ipcMain.handle('ubuntu', (_, c) => run('docker', ['run', '--rm', 'ubuntu:24.04', 'bash', '-lc', String(c)]));

function create() {
  const w = new BrowserWindow({
    width: 1000, height: 660, minWidth: 480, minHeight: 320, show: false,
    titleBarStyle: 'hiddenInset', trafficLightPosition: { x: 18, y: 20 },
    vibrancy: 'under-window', visualEffectState: 'active', backgroundColor: '#00000000',
    webPreferences: { preload: path.join(__dirname, 'preload.js') }
  });
  w.once('ready-to-show', () => w.show());
  w.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
  w.loadFile(path.join(__dirname, '..', 'www', 'index.html'));
}

app.whenReady().then(() => {
  create();
  app.on('activate', () => { if (!BrowserWindow.getAllWindows().length) create(); });
});
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
