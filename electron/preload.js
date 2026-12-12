const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('native', {
  platform: process.platform,
  arch: process.arch,
  run: c => ipcRenderer.invoke('run', c),
  ubuntu: c => ipcRenderer.invoke('ubuntu', c)
});
