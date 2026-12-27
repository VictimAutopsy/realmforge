const { contextBridge, ipcRenderer } = require('electron'), run = +new URLSearchParams(location.search).get('run');
contextBridge.exposeInMainWorld('desktop', {
  full: v => ipcRenderer.send('full', v), isFull: () => ipcRenderer.sendSync('isFull'), onFull: f => ipcRenderer.on('full', (e, v) => f(v)), quit: () => ipcRenderer.send('quit'),
  /* updates: hold waits while the newest version is looked up, beat says it is still starting, alive says it has started, use starts the one that is waiting */
  version: () => ipcRenderer.sendSync('version'), hold: () => ipcRenderer.invoke('hold', run), beat: () => ipcRenderer.send('beat', run), alive: () => ipcRenderer.send('alive', run), use: () => ipcRenderer.send('use', run), onUpdate: f => ipcRenderer.on('update', (e, v) => f(v)),
  /* friends in the same house (near.js): open and close one's own game, look for others, say how many are there */
  near: { open: code => ipcRenderer.invoke('near-open', String(code)), close: () => ipcRenderer.send('near-close'), look: v => ipcRenderer.send('near-look', !!v), tell: c => ipcRenderer.send('near-tell', c), onFound: f => ipcRenderer.on('near', (e, l) => f(l)) }
});
