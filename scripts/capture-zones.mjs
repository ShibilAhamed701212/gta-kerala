// Automated Headless Chrome CDP Screenshot & Runtime Verification Capture Script.
// Zero npm dependencies: uses Node v26 native fetch + WebSocket + built-in HTTP static server.
import fs from 'node:fs'
import path from 'node:path'
import http from 'node:http'
import { spawn } from 'node:child_process'

const ROOT = process.cwd()
const OUT_DIR = path.join(ROOT, 'docs', 'comparisons', 'game')
const ENV_DIR = path.join(ROOT, 'docs', 'comparisons')
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const PORT = 8123
const CDP_PORT = 9333

fs.mkdirSync(OUT_DIR, { recursive: true })

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.geojson': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json',
  '.bin': 'application/octet-stream',
  '.wasm': 'application/wasm',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg',
  '.pbf': 'application/octet-stream',
}

function startServer() {
  return new Promise(resolve => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent((req.url || '/').split('?')[0])
      let filePath = path.join(ROOT, urlPath === '/' ? 'index.html' : urlPath)
      if (!filePath.startsWith(ROOT)) { res.writeHead(403); res.end(); return }
      if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) filePath = path.join(filePath, 'index.html')
      if (!fs.existsSync(filePath)) { res.writeHead(404); res.end('Not found'); return }
      const ext = path.extname(filePath).toLowerCase()
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Cache-Control': 'no-cache' })
      fs.createReadStream(filePath).pipe(res)
    })
    server.listen(PORT, '127.0.0.1', () => resolve(server))
  })
}

async function waitForCDP(timeoutMs = 15000) {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await fetch(`http://127.0.0.1:${CDP_PORT}/json/version`)
      if (r.ok) return await r.json()
    } catch {}
    await new Promise(r => setTimeout(r, 300))
  }
  throw new Error('Chrome DevTools Protocol failed to start')
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl)
    this.id = 0
    this.pending = new Map()
    this.consoleErrors = []
    this.ready = new Promise((resolve, reject) => {
      this.ws.onopen = resolve
      this.ws.onerror = reject
    })
    this.ws.onmessage = ev => {
      const msg = JSON.parse(ev.data)
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id)
        this.pending.delete(msg.id)
        if (msg.error) reject(new Error(msg.error.message))
        else resolve(msg.result)
      } else if (msg.method === 'Runtime.exceptionThrown') {
        this.consoleErrors.push(msg.params.exceptionDetails?.text || 'Runtime exception')
      } else if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
        this.consoleErrors.push((msg.params.args || []).map(a => a.value || a.description).join(' '))
      }
    }
  }
  async send(method, params = {}) {
    await this.ready
    const id = ++this.id
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject })
      this.ws.send(JSON.stringify({ id, method, params }))
    })
  }
  async eval(expr) {
    const res = await this.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })
    return res.result?.value
  }
  async screenshot(outFile) {
    const res = await this.send('Page.captureScreenshot', { format: 'png' })
    fs.writeFileSync(outFile, Buffer.from(res.data, 'base64'))
  }
  close() { try { this.ws.close() } catch {} }
}

const sleep = ms => new Promise(r => setTimeout(r, ms))

async function main() {
  const server = await startServer()
  const userDataDir = `/tmp/kerala-chrome-${Date.now()}`
  fs.mkdirSync(userDataDir, { recursive: true })
  const chrome = spawn(CHROME, [
    '--headless=new',
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--use-gl=angle',
    '--use-angle=metal',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--window-size=1280,720',
    `--remote-debugging-port=${CDP_PORT}`,
    `--user-data-dir=${userDataDir}`,
    'about:blank',
  ], { stdio: 'ignore' })

  const results = { capturedAt: new Date().toISOString(), environments: {}, zones: [] }
  try {
    await waitForCDP()
    const newTab = await (await fetch(`http://127.0.0.1:${CDP_PORT}/json/new?about:blank`, { method: 'PUT' })).json()
    const cdp = new CDPClient(newTab.webSocketDebuggerUrl)
    await cdp.send('Page.enable')
    await cdp.send('Runtime.enable')
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false })

    // 1. Verify Environment 1: world.html (Statewide MapLibre map)
    console.log('[env 1/3] Capturing world.html...')
    cdp.consoleErrors = []
    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${PORT}/world.html#15.5/9.9658/76.2428/15/58` })
    await sleep(9000)
    const worldPlace = await cdp.eval(`document.getElementById('place')?.textContent`)
    await cdp.screenshot(path.join(ENV_DIR, 'env-world-map.png'))
    results.environments.worldMap = { placeHud: worldPlace, errors: cdp.consoleErrors.slice(0, 10) }
    console.log(`  world.html place="${worldPlace}" errors=${cdp.consoleErrors.length}`)

    // 2. Verify Environment 3: index.html?play=1 (Independent GTA gameplay)
    console.log('[env 2/3] Capturing index.html?play=1...')
    cdp.consoleErrors = []
    await cdp.send('Page.navigate', { url: `http://127.0.0.1:${PORT}/index.html?play=1` })
    await sleep(9000)
    const hasApi = await cdp.eval(`!!window.KERALA_API`)
    await cdp.screenshot(path.join(ENV_DIR, 'env-gta-game.png'))
    results.environments.gtaGame = { hasKeralaApi: hasApi, errors: cdp.consoleErrors.slice(0, 10) }
    console.log(`  index.html KERALA_API=${hasApi} errors=${cdp.consoleErrors.length}`)

    // 3. Capture all 4 Kochi Reference Zones in roam.html
    const meta = JSON.parse(fs.readFileSync('assets/maps/kochi/zones-meta.json', 'utf8'))
    for (const z of meta.zones) {
      console.log(`[zone] Loading ${z.name} (${z.center[0]}, ${z.center[1]})...`)
      cdp.consoleErrors = []
      const url = `http://127.0.0.1:${PORT}/roam.html?lat=${z.center[0]}&lon=${z.center[1]}&bearing=${z.bearing || 0}&capture=1`
      await cdp.send('Page.navigate', { url })
      let ready = false
      for (let i = 0; i < 45; i++) {
        await sleep(1000)
        ready = await cdp.eval(`!!window.__ROAM_DEBUG__?.ready`)
        if (ready) break
      }
      if (!ready) {
        console.log(`  TIMEOUT waiting for ${z.id}`)
        results.zones.push({ id: z.id, ready: false, errors: cdp.consoleErrors.slice(0, 10) })
        continue
      }
      // Switch to crisp clear daylight and stream surrounding blocks smoothly
      await cdp.eval(`window.__ROAM_DEBUG__.setDayClear()`)
      for (let w = 0; w < 6; w++) {
        await cdp.eval(`window.__ROAM_DEBUG__.warmCells(4)`)
        await sleep(250)
      }
      await sleep(1200)
      await cdp.eval(`window.__ROAM_DEBUG__.forceRender()`)
      const state = await cdp.eval(`window.__ROAM_DEBUG__.getState()`)
      const streetPng = path.join(OUT_DIR, `${z.id}-street.png`)
      await cdp.screenshot(streetPng)

      // Aerial oblique overview shot showing real block geometry & roof diversity
      const [ax, ay, az] = z.aerialOffset || [80, 105, 85]
      await cdp.eval(`window.__ROAM_DEBUG__.setCameraShot([${ax},${ay},${az}],[0,2,0],false)`)
      await sleep(800)
      await cdp.eval(`window.__ROAM_DEBUG__.forceRender()`)
      const aerialPng = path.join(OUT_DIR, `${z.id}-aerial.png`)
      await cdp.screenshot(aerialPng)

      results.zones.push({
        id: z.id,
        name: z.name,
        ready: true,
        placeHud: state.placeHud,
        roadHud: state.roadHud,
        demZoom: state.demZoom,
        chunks: state.chunks,
        stats: state.stats,
        life: state.life,
        info: state.info,
        streetScreenshot: `game/${z.id}-street.png`,
        aerialScreenshot: `game/${z.id}-aerial.png`,
        errors: cdp.consoleErrors.slice(0, 10),
      })
      console.log(`  [ok] ${z.id}: HUD="${state.placeHud}" DEM=z${state.demZoom} blds_v=${state.stats.verifiedBuildings} tris=${state.info.triangles} errs=${cdp.consoleErrors.length}`)
      if (cdp.consoleErrors.length) console.log('  [errs]', cdp.consoleErrors.slice(0, 5))
    }

    cdp.close()
  } finally {
    fs.writeFileSync(path.join(ENV_DIR, 'capture-report.json'), JSON.stringify(results, null, 2))
    chrome.kill('SIGKILL')
    server.close()
    try { fs.rmSync(userDataDir, { recursive: true, force: true }) } catch {}
  }
}

main().catch(err => { console.error(err); process.exit(1) })
