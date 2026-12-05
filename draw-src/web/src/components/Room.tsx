import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { RealtimeChannel } from '@supabase/supabase-js'
import { supabase } from '../lib/supabase'
import { rpc, getSession, saveSession, dropSession, getName, setName, syncClock, serverNow, ApiError, type Session } from '../lib/api'
import type { Room as RoomT, Player, Message } from '../lib/types'
import { DrawBus, type DrawEvent } from '../lib/bus'
import Lobby from './Lobby'
import Game from './Game'
import Results from './Results'
import { Card, Btn, Spinner, Logo } from './ui'

type Conn = 'connecting' | 'online' | 'reconnecting'

export default function Room({ code, go }: { code: string; go: (path: string) => void }) {
  const [session, setSession] = useState<Session | null>(() => getSession(code))
  const [room, setRoom] = useState<RoomT | null>(null)
  const [players, setPlayers] = useState<Player[]>([])
  const [messages, setMessages] = useState<Message[]>([])
  const [online, setOnline] = useState<Set<string>>(new Set())
  const [conn, setConn] = useState<Conn>('connecting')
  const [error, setError] = useState<string | null>(null)
  const [notFound, setNotFound] = useState(false)
  const bus = useMemo(() => new DrawBus(), [])
  const chanRef = useRef<RealtimeChannel | null>(null)
  const roomIdRef = useRef<string | null>(null)

  // ---------- data loading ----------
  const loadAll = useCallback(async () => {
    const { data: r, error: e } = await supabase.from('dg_rooms').select('*').eq('code', code).maybeSingle()
    if (e) throw e
    if (!r) { setNotFound(true); return null }
    roomIdRef.current = r.id
    setRoom(r as RoomT)
    const [{ data: ps }, { data: ms }] = await Promise.all([
      supabase.from('dg_players').select('*').eq('room_id', r.id).order('seat'),
      supabase.from('dg_messages').select('*').eq('room_id', r.id).order('id', { ascending: false }).limit(80),
    ])
    setPlayers((ps ?? []) as Player[])
    setMessages(((ms ?? []) as Message[]).reverse())
    return r as RoomT
  }, [code])

  const loadPlayers = useCallback(async () => {
    if (!roomIdRef.current) return
    const { data } = await supabase.from('dg_players').select('*').eq('room_id', roomIdRef.current).order('seat')
    if (data) setPlayers(data as Player[])
  }, [])

  // ---------- validate stored session ----------
  useEffect(() => {
    if (!session) return
    rpc('dg_rejoin', { p_code: code, p_token: session.token }).catch((e: ApiError) => {
      if (e.code === 'unauthorized') { dropSession(code); setSession(null) }
    })
  }, [session, code])

  // ---------- realtime channel with auto-reconnect ----------
  useEffect(() => {
    let disposed = false
    let retry: number | null = null

    const connect = async () => {
      if (disposed) return
      setConn((c) => (c === 'online' ? 'reconnecting' : c))
      try {
        await syncClock()
        const r = await loadAll()
        if (!r || disposed) return
        const old = chanRef.current; chanRef.current = null
        if (old) await supabase.removeChannel(old)
        const ch = supabase.channel(`dg:${r.id}`, {
          config: { broadcast: { self: false, ack: false }, presence: { key: session?.player_id ?? `viewer-${Math.random()}` } },
        })
        ch.on('postgres_changes', { event: '*', schema: 'public', table: 'dg_rooms', filter: `id=eq.${r.id}` }, (p) => {
          if (p.eventType === 'DELETE') { setNotFound(true); return }
          setRoom(p.new as RoomT)
        })
          .on('postgres_changes', { event: '*', schema: 'public', table: 'dg_players', filter: `room_id=eq.${r.id}` }, () => { void loadPlayers() })
          .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'dg_messages', filter: `room_id=eq.${r.id}` }, (p) => {
            const m = p.new as Message
            setMessages((prev) => (prev.some((x) => x.id === m.id) ? prev : [...prev.slice(-150), m]))
          })
          .on('broadcast', { event: 'd' }, ({ payload }) => bus.emit(payload as DrawEvent))
          .on('presence', { event: 'sync' }, () => {
            setOnline(new Set(Object.keys(ch.presenceState())))
          })
        chanRef.current = ch
        ch.subscribe(async (status) => {
          if (disposed || chanRef.current !== ch) return
          if (status === 'SUBSCRIBED') {
            setConn('online')
            if (session) await ch.track({ at: Date.now() })
            // anything missed while offline
            void loadAll(); bus.ready()
          } else if (status === 'CHANNEL_ERROR' || status === 'TIMED_OUT' || status === 'CLOSED') {
            setConn('reconnecting')
            if (retry) clearTimeout(retry)
            retry = window.setTimeout(connect, 2500)
          }
        })
        bus.sender = (e) => { void ch.send({ type: 'broadcast', event: 'd', payload: e }) }
      } catch {
        setConn('reconnecting')
        if (retry) clearTimeout(retry)
        retry = window.setTimeout(connect, 3000)
      }
    }

    void connect()
    const onOnline = () => { void connect() }
    const onVisible = () => {
      if (document.visibilityState !== 'visible') return
      const st = chanRef.current?.state
      if (st !== 'joined') void connect(); else { void loadAll(); void syncClock() }
    }
    const onOffline = () => setConn('reconnecting')
    window.addEventListener('online', onOnline)
    window.addEventListener('offline', onOffline)
    document.addEventListener('visibilitychange', onVisible)
    return () => {
      disposed = true
      if (retry) clearTimeout(retry)
      window.removeEventListener('online', onOnline)
      window.removeEventListener('offline', onOffline)
      document.removeEventListener('visibilitychange', onVisible)
      bus.sender = null
      if (chanRef.current) { void supabase.removeChannel(chanRef.current); chanRef.current = null }
    }
  }, [code, session, loadAll, loadPlayers, bus])

  // ---------- server-driven clock: ask the server to advance when a deadline passes ----------
  useEffect(() => {
    if (!room || !session) return
    const deadline = room.status === 'drawing' ? room.ends_at : room.status === 'round_end' ? room.next_at : null
    if (!deadline) return
    const t = new Date(deadline).getTime()
    let timer: number
    const fire = async () => {
      try { await rpc('dg_tick', { p_code: code, p_token: session.token }) } catch { /* retry below */ }
      timer = window.setTimeout(fire, 2000) // keep nudging until the realtime update arrives
    }
    timer = window.setTimeout(fire, Math.max(0, t - serverNow()) + 150)
    return () => clearTimeout(timer)
  }, [room?.status, room?.ends_at, room?.next_at, room?.round_no, session, code])

  // keep the session list tidy
  useEffect(() => { if (session) saveSession(session) }, [session])

  const leave = async () => {
    if (session) { try { await rpc('dg_leave', { p_code: code, p_token: session.token }) } catch { /* */ } }
    dropSession(code); go('/')
  }

  // ---------- render ----------
  if (notFound) return (
    <Centered>
      <div className="text-5xl">🫥</div>
      <h2 className="mt-3 font-display text-2xl font-extrabold text-slate-800">الغرفة غير موجودة</h2>
      <p className="mt-1 text-slate-500">ربما انتهت صلاحيتها أو الرمز غير صحيح.</p>
      <Btn className="mt-5 w-full" onClick={() => go('/')}>العودة للرئيسية</Btn>
    </Centered>
  )

  if (!room) return <Centered><Spinner /><p className="mt-3 text-slate-500">جارِ الاتصال بالغرفة…</p></Centered>

  if (!session) return (
    <JoinForm code={code} full={players.length >= 2} error={error} onJoin={async (name) => {
      setError(null)
      try {
        setName(name)
        const res = await rpc<{ code: string; player_id: string; token: string }>('dg_join_room', { p_code: code, p_name: name })
        const s = { code: res.code, player_id: res.player_id, token: res.token }
        saveSession(s); setSession(s)
      } catch (e) { setError((e as Error).message) }
    }} go={go} />
  )

  const me = players.find((p) => p.id === session.player_id)
  const banner = conn !== 'online' && (
    <div className="fixed inset-x-0 top-0 z-50 flex justify-center p-2">
      <div className="flex items-center gap-2 rounded-full bg-amber-500 px-4 py-1.5 text-sm font-bold text-white shadow-lg">
        <Spinner small /> {conn === 'connecting' ? 'جارِ الاتصال…' : 'انقطع الاتصال — نحاول إعادة الاتصال…'}
      </div>
    </div>
  )

  const props = { room, players, me, session, online, messages, code, bus, leave, go }
  return (
    <>
      {banner}
      {room.status === 'lobby' && <Lobby {...props} />}
      {(room.status === 'drawing' || room.status === 'round_end') && <Game {...props} />}
      {room.status === 'finished' && <Results {...props} />}
    </>
  )
}

function Centered({ children }: { children: React.ReactNode }) {
  return <div className="flex min-h-[100dvh] items-center justify-center p-5"><Card className="w-full max-w-sm text-center">{children}</Card></div>
}

function JoinForm({ code, onJoin, error, full, go }: { code: string; onJoin: (n: string) => Promise<void>; error: string | null; full: boolean; go: (p: string) => void }) {
  const [name, setN] = useState(getName())
  const [busy, setBusy] = useState(false)
  return (
    <div className="flex min-h-[100dvh] flex-col items-center justify-center p-5">
      <Logo small />
      <Card className="mt-6 w-full max-w-sm animate-rise">
        <p className="text-center text-slate-500">تمت دعوتك إلى الغرفة</p>
        <div className="my-2 text-center font-display text-4xl font-extrabold tracking-[0.3em] text-violet-700" dir="ltr">{code}</div>
        {full ? (
          <p className="rounded-xl bg-rose-50 p-3 text-center font-bold text-rose-600">الغرفة ممتلئة (لاعبان فقط) 😔</p>
        ) : (
          <form onSubmit={async (e) => { e.preventDefault(); if (!name.trim()) return; setBusy(true); await onJoin(name.trim()); setBusy(false) }}>
            <label className="mb-1 block text-sm font-bold text-slate-600">اسمك</label>
            <input value={name} onChange={(e) => setN(e.target.value)} maxLength={20} autoFocus placeholder="مثلاً: سارة"
              className="w-full rounded-2xl border-2 border-slate-200 bg-white px-4 py-3 text-lg outline-none transition focus:border-violet-500" />
            {error && <p className="mt-2 text-sm font-bold text-rose-600">{error}</p>}
            <Btn type="submit" className="mt-4 w-full" disabled={busy || !name.trim()}>{busy ? <Spinner small /> : 'ادخل والعب 🎨'}</Btn>
          </form>
        )}
        <button onClick={() => go('/')} className="mt-3 w-full text-sm font-bold text-slate-400">الصفحة الرئيسية</button>
      </Card>
    </div>
  )
}
