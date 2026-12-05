// Test-only stand-in for Supabase: real Postgres functions (as role anon),
// postgres_changes via LISTEN/NOTIFY, broadcast + presence relay over WebSocket.
import http from 'node:http'
import fs from 'node:fs'
import path from 'node:path'
import pg from 'pg'
import { WebSocketServer } from 'ws'

const DIST = process.argv[2]
const pool = new pg.Pool({ host: '/tmp', user: 'postgres', database: 'postgres', max: 10 })
const listener = new pg.Client({ host: '/tmp', user: 'postgres', database: 'postgres' })

await pool.query(`
create or replace function public.dg_test_notify() returns trigger language plpgsql as $$
begin
  perform pg_notify('dg', json_build_object('table', TG_TABLE_NAME, 'type', TG_OP,
    'new', case when TG_OP = 'DELETE' then null else row_to_json(NEW) end,
    'old', case when TG_OP = 'DELETE' then row_to_json(OLD) else null end)::text);
  return null;
end $$;
do $$ declare t text; begin
  foreach t in array array['dg_rooms','dg_players','dg_messages'] loop
    execute format('drop trigger if exists dg_test_%1$s on public.%1$s', t);
    execute format('create trigger dg_test_%1$s after insert or update or delete on public.%1$s for each row execute function public.dg_test_notify()', t);
  end loop; end $$;`)

const clients = new Set() // {ws, topic, key, filters:[{table, col, val}]}
await listener.connect()
await listener.query('listen dg')
listener.on('notification', (n) => {
  const ev = JSON.parse(n.payload)
  const row = ev.new ?? ev.old
  for (const c of clients) {
    for (const f of c.filters) {
      if (f.table !== ev.table) continue
      if (f.event !== '*' && f.event !== ev.type) continue
      if (f.col && String(row[f.col]) !== f.val) continue
      c.ws.send(JSON.stringify({ kind: 'pg', id: f.id, payload: { eventType: ev.type, new: ev.new ?? {}, old: ev.old ?? {} } }))
    }
  }
})

const presence = new Map() // topic -> Map(key -> meta)
const pushPresence = (topic) => {
  const state = Object.fromEntries([...(presence.get(topic) ?? new Map())].map(([k, v]) => [k, [v]]))
  for (const c of clients) if (c.topic === topic) c.ws.send(JSON.stringify({ kind: 'presence', state }))
}

async function asAnon(sql, params) {
  const c = await pool.connect()
  try { await c.query('begin; set local role anon'); const r = await c.query(sql, params); await c.query('commit'); return r }
  catch (e) { await c.query('rollback').catch(() => {}); throw e } finally { c.release() }
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x')
  if (req.method === 'POST' && url.pathname.startsWith('/api/')) {
    let body = ''; for await (const ch of req) body += ch
    const j = JSON.parse(body || '{}')
    try {
      let data
      if (url.pathname === '/api/rpc') {
        const keys = Object.keys(j.args)
        const r = await asAnon(`select public.${j.fn.replace(/\W/g, '')}(${keys.map((k, i) => `${k} => $${i + 1}`).join(',')}) as v`, keys.map((k) => j.args[k]))
        data = r.rows[0].v
      } else {
        const where = j.eq.map(([c], i) => `${c.replace(/\W/g, '')} = $${i + 1}`).join(' and ')
        const order = j.order ? ` order by ${j.order[0].replace(/\W/g, '')} ${j.order[1] ? 'asc' : 'desc'}` : ''
        const r = await asAnon(`select * from public.${j.table.replace(/\W/g, '')}${where ? ' where ' + where : ''}${order}${j.limit ? ' limit ' + (+j.limit) : ''}`, j.eq.map((e) => e[1]))
        data = r.rows
      }
      res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ data }))
    } catch (e) {
      res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify({ error: { message: e.message } }))
    }
    return
  }
  let f = path.join(DIST, url.pathname === '/' ? 'index.html' : url.pathname)
  if (!fs.existsSync(f)) f = path.join(DIST, 'index.html')
  const type = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html' }[path.extname(f)] ?? 'application/octet-stream'
  res.writeHead(200, { 'content-type': type }); fs.createReadStream(f).pipe(res)
})

new WebSocketServer({ server }).on('connection', (ws) => {
  const c = { ws, topic: null, key: null, filters: [] }
  clients.add(c)
  ws.on('message', (raw) => {
    const m = JSON.parse(raw)
    if (m.kind === 'join') { c.topic = m.topic; c.key = m.key; c.filters = m.filters; ws.send(JSON.stringify({ kind: 'joined' })); pushPresence(c.topic) }
    if (m.kind === 'broadcast') for (const o of clients) if (o !== c && o.topic === c.topic) o.ws.send(JSON.stringify({ kind: 'broadcast', event: m.event, payload: m.payload }))
    if (m.kind === 'track') { if (!presence.has(c.topic)) presence.set(c.topic, new Map()); presence.get(c.topic).set(c.key, m.meta); pushPresence(c.topic) }
  })
  ws.on('close', () => { clients.delete(c); if (c.topic && presence.get(c.topic)?.delete(c.key)) pushPresence(c.topic) })
})

server.listen(4173, () => console.log('test server on :4173'))
