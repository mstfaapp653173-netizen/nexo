import { useEffect, useRef, useState } from 'react'
import confetti from 'canvas-confetti'
import { rpc, serverNow, type Session } from '../lib/api'
import type { Room, Player, Message } from '../lib/types'
import { catLabel } from '../lib/types'
import type { DrawBus } from '../lib/bus'
import { sfx, isMuted, setMuted } from '../lib/sound'
import DrawCanvas from './DrawCanvas'
import { Avatar, Btn, useToasts } from './ui'

interface Props { room: Room; players: Player[]; me?: Player; session: Session; online: Set<string>; messages: Message[]; code: string; bus: DrawBus; leave: () => void }

const TRY_AGAIN = ['حاول مرة أخرى! 💪', 'ليس بعد… ركّز في الرسم 👀', 'لا تستسلم! 🔥', 'فكّر بطريقة أخرى 🤔', 'قريباً ستعرفها! ✨']

function useNow(active: boolean) {
  const [now, setNow] = useState(serverNow())
  useEffect(() => {
    if (!active) return
    const t = setInterval(() => setNow(serverNow()), 250)
    return () => clearInterval(t)
  }, [active])
  return now
}

export const celebrate = () => {
  const colors = ['#8b5cf6', '#ec4899', '#f59e0b', '#22c55e', '#38bdf8']
  confetti({ particleCount: 110, spread: 80, origin: { y: 0.6 }, colors, disableForReducedMotion: true })
  setTimeout(() => confetti({ particleCount: 60, angle: 60, spread: 60, origin: { x: 0 }, colors }), 200)
  setTimeout(() => confetti({ particleCount: 60, angle: 120, spread: 60, origin: { x: 1 }, colors }), 350)
}

export default function Game({ room, players, session, online, messages, code, bus, leave }: Props) {
  const isDrawer = room.drawer_id === session.player_id
  const drawing = room.status === 'drawing'
  const [word, setWord] = useState<{ word: string; can_change: boolean } | null>(null)
  const [muted, setMute] = useState(isMuted())
  const { push, view } = useToasts()
  const now = useNow(true)

  // drawer fetches the secret word from the server (only the drawer is allowed to)
  useEffect(() => {
    setWord(null)
    if (!drawing || !isDrawer) return
    let alive = true
    const get = () => rpc<{ word: string; can_change: boolean } | null>('dg_get_word', { p_code: code, p_token: session.token })
      .then((w) => { if (alive) setWord(w) }).catch(() => { if (alive) setTimeout(get, 1500) })
    get()
    return () => { alive = false }
  }, [drawing, isDrawer, room.round_no, room.word_changes, code, session.token])

  // sounds at round start
  const lastRound = useRef(room.round_no)
  useEffect(() => {
    if (drawing && lastRound.current !== room.round_no) sfx.start()
    lastRound.current = room.round_no
  }, [drawing, room.round_no])

  // timer
  const total = room.round_seconds * 1000
  const left = drawing && room.ends_at ? Math.max(0, new Date(room.ends_at).getTime() - now) : 0
  const secs = Math.ceil(left / 1000)
  const lastSec = useRef(secs)
  useEffect(() => {
    if (drawing && secs !== lastSec.current && secs <= 10 && secs > 0) sfx.tick()
    lastSec.current = secs
  }, [secs, drawing])

  // react to new messages (both players see the celebration)
  const seen = useRef<number>(messages.length ? messages[messages.length - 1].id : 0)
  useEffect(() => {
    const fresh = messages.filter((m) => m.id > seen.current)
    if (!fresh.length) return
    seen.current = fresh[fresh.length - 1].id
    for (const m of fresh) {
      if (m.kind === 'correct') { celebrate(); sfx.correct() }
      else if (m.kind === 'close' && isDrawer) push('اقترب جداً! 🔥', 'warn')
      else if (m.player_id && m.player_id !== session.player_id) sfx.message()
    }
  }, [messages, isDrawer, session.player_id, push])

  const drawer = players.find((p) => p.id === room.drawer_id)
  const ringPct = drawing ? left / total : 0
  const urgent = drawing && secs <= 10

  const changeWord = async () => {
    try { const w = await rpc<{ word: string; can_change: boolean }>('dg_change_word', { p_code: code, p_token: session.token }); setWord(w) }
    catch (e) { push((e as Error).message, 'bad') }
  }

  return (
    <div className="mx-auto flex h-[100dvh] max-w-5xl flex-col px-3 pb-2 pt-2 lg:px-6">
      {view}
      {/* header */}
      <div className="flex items-center gap-2">
        <div className="rounded-2xl bg-white/80 px-3 py-1.5 text-sm font-extrabold text-violet-700 shadow-sm backdrop-blur">
          الجولة {room.round_no}/{room.total_rounds}
        </div>
        <div className="hidden truncate text-xs font-bold text-slate-400 sm:block">{catLabel(room.category)}</div>
        <div className="flex-1" />
        <TimerRing pct={ringPct} secs={drawing ? secs : 0} urgent={urgent} />
        <div className="flex-1" />
        <button onClick={() => { setMuted(!muted); setMute(!muted) }} className="h-9 w-9 rounded-xl bg-white/80 text-lg shadow-sm" aria-label="الصوت">{muted ? '🔇' : '🔊'}</button>
        <button onClick={() => { if (confirm('هل تريد مغادرة اللعبة؟')) leave() }} className="h-9 w-9 rounded-xl bg-white/80 text-lg shadow-sm" aria-label="خروج">🚪</button>
      </div>

      {/* scores */}
      <div className="mt-2 grid grid-cols-2 gap-2">
        {[...players].sort((a, b) => a.seat - b.seat).map((p) => (
          <div key={p.id} className={`flex items-center gap-2 rounded-2xl p-1.5 pe-3 shadow-sm transition ${p.id === room.drawer_id ? 'bg-violet-600 text-white' : 'bg-white/85 text-slate-800'}`}>
            <Avatar name={p.name} seat={p.seat} online={online.has(p.id)} />
            <div className="min-w-0 flex-1">
              <div className="truncate text-sm font-bold">{p.name}{p.id === session.player_id ? ' (أنت)' : ''}</div>
              <div className={`text-xs ${p.id === room.drawer_id ? 'text-violet-200' : 'text-slate-400'}`}>{p.id === room.drawer_id ? '✏️ يرسم' : '🔍 يخمّن'}</div>
            </div>
            <div key={p.score} className="animate-pop font-display text-2xl font-extrabold">{p.score}</div>
          </div>
        ))}
      </div>

      <div className="mt-2 flex min-h-0 flex-1 flex-col gap-2 lg:flex-row">
        {/* board */}
        <div className="flex flex-col lg:w-[62%]">
          <div className="mb-2 flex min-h-[44px] items-center justify-center gap-2 rounded-2xl bg-white/85 px-3 py-1.5 shadow-sm">
            {isDrawer ? (
              word ? (
                <>
                  <span className="text-sm text-slate-500">ارسم:</span>
                  <span className="font-display text-2xl font-extrabold text-violet-700">{word.word}</span>
                  {word.can_change && drawing && (
                    <button onClick={changeWord} className="ms-auto rounded-xl bg-violet-100 px-2.5 py-1 text-xs font-bold text-violet-700">🔄 كلمة أخرى</button>
                  )}
                </>
              ) : <span className="text-sm text-slate-400">{drawing ? 'جارِ جلب الكلمة…' : '—'}</span>
            ) : drawing && room.word_hint ? (
              <>
                <span className="font-mono text-xl font-bold tracking-wider text-slate-700" dir="rtl">{room.word_hint}</span>
                <span className="text-xs text-slate-400">({room.word_hint.split(' ').filter((x) => x === '_').length} حرف)</span>
              </>
            ) : <span className="text-sm text-slate-400">—</span>}
          </div>
          <DrawCanvas bus={bus} isDrawer={isDrawer && drawing} roundKey={`${room.id}:${room.round_no}`} storageKey={`dg_strokes_${code}_${room.round_no}`} />
        </div>

        {/* chat */}
        <Chat messages={messages} players={players} session={session} code={code} isDrawer={isDrawer} drawing={drawing} push={push} />
      </div>

      {room.status === 'round_end' && room.last_result && (
        <RoundOverlay room={room} players={players} session={session} now={now} drawerName={drawer?.name} />
      )}
    </div>
  )
}

function TimerRing({ pct, secs, urgent }: { pct: number; secs: number; urgent: boolean }) {
  const r = 22, c = 2 * Math.PI * r
  return (
    <div className={`relative h-14 w-14 ${urgent ? 'animate-shake' : ''}`} key={urgent ? secs : 'calm'}>
      <svg viewBox="0 0 56 56" className="h-full w-full -rotate-90">
        <circle cx="28" cy="28" r={r} fill="white" stroke="#ede9fe" strokeWidth="6" />
        <circle cx="28" cy="28" r={r} fill="none" stroke={urgent ? '#ef4444' : pct < 0.4 ? '#f59e0b' : '#8b5cf6'} strokeWidth="6" strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - pct)} style={{ transition: 'stroke-dashoffset .25s linear, stroke .3s' }} />
      </svg>
      <div className={`absolute inset-0 flex items-center justify-center font-display text-lg font-extrabold ${urgent ? 'text-rose-600' : 'text-slate-700'}`}>{secs}</div>
    </div>
  )
}

function Chat({ messages, players, session, code, isDrawer, drawing, push }: {
  messages: Message[]; players: Player[]; session: Session; code: string; isDrawer: boolean; drawing: boolean
  push: (t: string, tone?: 'good' | 'warn' | 'bad' | 'info') => void
}) {
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)
  const [shake, setShake] = useState(0)
  const listRef = useRef<HTMLDivElement>(null)
  const name = (id: string | null) => players.find((p) => p.id === id)?.name ?? '—'

  useEffect(() => { listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' }) }, [messages.length])

  const send = async (e: React.FormEvent) => {
    e.preventDefault()
    const t = text.trim(); if (!t || sending) return
    setSending(true)
    try {
      const r = await rpc<{ result: string; points?: number }>('dg_send', { p_code: code, p_token: session.token, p_text: t })
      switch (r.result) {
        case 'correct': push(`إجابة صحيحة! +${r.points} 🎉`, 'good'); setText(''); break
        case 'close': push('اقتربت! 🔥', 'warn'); sfx.close(); setText(''); break
        case 'wrong': push(TRY_AGAIN[Math.floor(Math.random() * TRY_AGAIN.length)], 'info'); sfx.wrong(); setShake((n) => n + 1); setText(''); break
        case 'blocked': push('لا تكتب الكلمة السرية! 🤫', 'bad'); setShake((n) => n + 1); break
        case 'slow_down': push('على مهلك 😅', 'info'); break
        case 'late': push('انتهى الوقت ⏰', 'warn'); setText(''); break
        default: setText('')
      }
    } catch (err) { push((err as Error).message, 'bad') } finally { setSending(false) }
  }

  const visible = messages.slice(-80)

  return (
    <div className="flex min-h-[150px] flex-1 flex-col overflow-hidden rounded-2xl bg-white/85 shadow-sm ring-1 ring-black/5 backdrop-blur">
      <div ref={listRef} className="flex-1 space-y-1.5 overflow-y-auto p-2.5">
        {visible.map((m) => {
          const mine = m.player_id === session.player_id
          if (m.kind === 'system') return <div key={m.id} className="text-center"><span className="inline-block rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-500">{m.body}</span></div>
          if (m.kind === 'correct') return (
            <div key={m.id} className="animate-pop text-center"><span className="inline-block rounded-full bg-emerald-500 px-4 py-1.5 text-sm font-extrabold text-white shadow-md shadow-emerald-200">🎉 {mine ? 'أنت خمّنت' : `${name(m.player_id)} خمّن`} الكلمة الصحيحة!</span></div>
          )
          return (
            <div key={m.id} className={`flex animate-rise ${mine ? 'justify-start' : 'justify-end'}`}>
              <div className={`max-w-[80%] rounded-2xl px-3 py-1.5 text-[15px] ${mine ? 'rounded-br-md bg-violet-600 text-white' : 'rounded-bl-md bg-slate-100 text-slate-800'}`}>
                {!mine && <div className="text-[11px] font-bold text-slate-400">{name(m.player_id)}</div>}
                <span>{m.body}</span>
                {m.kind === 'close' && <span className="ms-1.5 rounded-full bg-amber-400 px-1.5 py-0.5 text-[10px] font-extrabold text-white">اقتربت!</span>}
                {m.kind === 'chat' && <span className="ms-1 text-[10px] opacity-60">💬</span>}
              </div>
            </div>
          )
        })}
      </div>
      <form onSubmit={send} key={shake} className={`flex gap-2 border-t border-slate-100 p-2 ${shake ? 'animate-shake' : ''}`}>
        <input value={text} onChange={(e) => setText(e.target.value)} maxLength={80} enterKeyHint="send" autoComplete="off"
          placeholder={drawing ? (isDrawer ? 'تلميح أو دردشة (بدون الكلمة)…' : 'اكتب تخمينك هنا…') : 'اكتب رسالة…'}
          className="min-w-0 flex-1 rounded-xl border-2 border-slate-200 bg-white px-3 py-2.5 text-base outline-none focus:border-violet-500" />
        <Btn type="submit" disabled={!text.trim() || sending} className="!rounded-xl !px-4 !py-2.5 !text-base">{isDrawer || !drawing ? 'إرسال' : 'خمّن'}</Btn>
      </form>
    </div>
  )
}

function RoundOverlay({ room, players, session, now, drawerName }: { room: Room; players: Player[]; session: Session; now: number; drawerName?: string }) {
  const r = room.last_result!
  const guesser = players.find((p) => p.id === r.guesser_id)
  const left = room.next_at ? Math.max(0, Math.ceil((new Date(room.next_at).getTime() - now) / 1000)) : 0
  const last = room.round_no >= room.total_rounds
  const iWon = r.guessed && (r.guesser_id === session.player_id || r.drawer_id === session.player_id)
  useEffect(() => { if (!r.guessed) sfx.timeup() }, [r.guessed])
  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-violet-950/40 p-5 backdrop-blur-sm">
      <div className="w-full max-w-sm animate-pop rounded-3xl bg-white p-6 text-center shadow-2xl">
        <div className="text-5xl">{r.guessed ? '🎉' : '⏰'}</div>
        <p className="mt-2 text-sm font-bold text-slate-500">{r.guessed ? 'إجابة صحيحة!' : 'انتهى الوقت!'} الكلمة كانت</p>
        <div className="my-2 font-display text-4xl font-extrabold text-violet-700">{r.word}</div>
        {r.guessed ? (
          <div className="mt-3 space-y-2">
            <Row label={`${guesser?.name ?? ''} خمّنها${r.ms ? ` في ${(r.ms / 1000).toFixed(1)} ث` : ''}`} pts={r.guesser_points} />
            <Row label={`${drawerName ?? ''} (الرسام)`} pts={r.drawer_points} />
          </div>
        ) : (
          <p className="mt-2 rounded-2xl bg-slate-50 p-3 font-bold text-slate-500">لا نقاط في هذه الجولة {iWon ? '' : '😅'}</p>
        )}
        <p className="mt-5 text-sm font-bold text-slate-400">{last ? 'النتائج النهائية خلال' : 'تتبدل الأدوار… الجولة التالية خلال'} {left}…</p>
      </div>
    </div>
  )
}

function Row({ label, pts }: { label: string; pts: number }) {
  return (
    <div className="flex items-center justify-between rounded-2xl bg-emerald-50 px-4 py-2.5">
      <span className="font-bold text-slate-700">{label}</span>
      <span className="font-display text-xl font-extrabold text-emerald-600">+{pts}</span>
    </div>
  )
}
