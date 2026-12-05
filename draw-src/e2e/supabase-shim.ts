// Test-only drop-in for src/lib/supabase.ts — same API surface the app uses.
/* eslint-disable @typescript-eslint/no-explicit-any */
export const configured = true

const post = async (p: string, body: unknown) => (await fetch(p, { method: 'POST', body: JSON.stringify(body) })).json()

class Query {
  t: string; eqs: [string, unknown][] = []; ord: [string, boolean] | null = null; lim: number | null = null; single = false
  constructor(t: string) { this.t = t }
  select() { return this }
  eq(c: string, v: unknown) { this.eqs.push([c, v]); return this }
  order(c: string, o?: { ascending?: boolean }) { this.ord = [c, o?.ascending !== false]; return this }
  limit(n: number) { this.lim = n; return this }
  maybeSingle() { this.single = true; return this }
  then(res: (v: any) => void, rej: (e: any) => void) {
    return post('/api/select', { table: this.t, eq: this.eqs, order: this.ord, limit: this.lim })
      .then((r) => res(r.error ? { data: null, error: r.error } : { data: this.single ? (r.data[0] ?? null) : r.data, error: null }), rej)
  }
}

class Channel {
  topic: string; key: string; handlers: any[] = []; ws: WebSocket | null = null; state = 'closed'; pres: Record<string, any> = {}
  constructor(topic: string, cfg: any) { this.topic = topic; this.key = cfg?.config?.presence?.key ?? 'anon' }
  on(type: string, filter: any, cb: any) { this.handlers.push({ type, filter, cb, id: this.handlers.length }); return this }
  subscribe(cb: (s: string) => void) {
    const ws = new WebSocket(location.origin.replace('http', 'ws'))
    this.ws = ws
    ws.onopen = () => {
      const filters = this.handlers.filter((h) => h.type === 'postgres_changes').map((h) => {
        const [col, val] = h.filter.filter ? h.filter.filter.split('=eq.') : [null, null]
        return { id: h.id, table: h.filter.table, event: h.filter.event, col, val }
      })
      ws.send(JSON.stringify({ kind: 'join', topic: this.topic, key: this.key, filters }))
    }
    ws.onmessage = (e) => {
      const m = JSON.parse(e.data)
      if (m.kind === 'joined') { this.state = 'joined'; cb('SUBSCRIBED') }
      if (m.kind === 'pg') this.handlers.find((h) => h.id === m.id)?.cb(m.payload)
      if (m.kind === 'broadcast') this.handlers.filter((h) => h.type === 'broadcast' && h.filter.event === m.event).forEach((h) => h.cb({ payload: m.payload }))
      if (m.kind === 'presence') { this.pres = m.state; this.handlers.filter((h) => h.type === 'presence').forEach((h) => h.cb()) }
    }
    ws.onclose = () => { if (this.state !== 'removed') { this.state = 'closed'; cb('CLOSED') } }
    return this
  }
  async send(m: any) { this.ws?.send(JSON.stringify({ kind: 'broadcast', event: m.event, payload: m.payload })); return 'ok' }
  async track(meta: any) { this.ws?.send(JSON.stringify({ kind: 'track', meta })) }
  presenceState() { return this.pres }
}

export const supabase: any = {
  rpc: async (fn: string, args: any) => { const r = await post('/api/rpc', { fn, args }); return r.error ? { data: null, error: r.error } : { data: r.data, error: null } },
  from: (t: string) => new Query(t),
  channel: (topic: string, cfg: any) => new Channel(topic, cfg),
  removeChannel: async (c: Channel) => { c.state = 'removed'; c.ws?.close() },
}
