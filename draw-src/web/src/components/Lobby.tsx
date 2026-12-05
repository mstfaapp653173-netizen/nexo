import { useEffect, useState } from 'react'
import { rpc, type Session } from '../lib/api'
import { CATEGORIES, type Room, type Player } from '../lib/types'
import { Card, Btn, Avatar, Logo, Spinner, useToasts } from './ui'

interface Props { room: Room; players: Player[]; me?: Player; session: Session; online: Set<string>; code: string; leave: () => void }

export default function Lobby({ room, players, session, online, code, leave }: Props) {
  const [busy, setBusy] = useState(false)
  const [sec, setSec] = useState(room.round_seconds)
  useEffect(() => setSec(room.round_seconds), [room.round_seconds])
  const { push, view } = useToasts()
  const isHost = room.host_id === session.player_id
  const link = `${location.origin}${location.pathname}#/room/${code}`

  const update = async (patch: Partial<{ rounds: number; seconds: number; category: string }>) => {
    try {
      await rpc('dg_update_settings', {
        p_code: code, p_token: session.token,
        p_rounds: patch.rounds ?? room.total_rounds, p_seconds: patch.seconds ?? room.round_seconds, p_category: patch.category ?? room.category,
      })
    } catch (e) { push((e as Error).message, 'bad') }
  }

  const share = async () => {
    const text = `تعال نلعب «ارسم وخمّن» 🎨 رمز الغرفة: ${code}`
    if (navigator.share) { try { await navigator.share({ title: 'ارسم وخمّن', text, url: link }); return } catch { /* cancelled */ } }
    copy()
  }
  const copy = async () => {
    try { await navigator.clipboard.writeText(link); push('تم نسخ الرابط ✅', 'good') }
    catch { prompt('انسخ الرابط:', link) }
  }

  const start = async () => {
    setBusy(true)
    try { await rpc('dg_start_game', { p_code: code, p_token: session.token }) } catch (e) { push((e as Error).message, 'bad') } finally { setBusy(false) }
  }

  const seats = [1, 2].map((s) => players.find((p) => p.seat === s))

  return (
    <div className="mx-auto flex min-h-[100dvh] max-w-md flex-col px-5 pb-8 pt-6">
      {view}
      <Logo small />
      <Card className="mt-5 animate-rise text-center">
        <p className="text-sm font-bold text-slate-500">رمز الغرفة</p>
        <div className="my-1 font-display text-5xl font-extrabold tracking-[0.3em] text-violet-700" dir="ltr">{code}</div>
        <div className="mt-3 grid grid-cols-2 gap-2">
          <Btn onClick={share} className="!py-3 !text-base">📤 مشاركة الرابط</Btn>
          <Btn variant="secondary" onClick={copy} className="!py-3 !text-base">📋 نسخ</Btn>
        </div>
      </Card>

      <Card className="mt-4 animate-rise [animation-delay:80ms]">
        <h3 className="mb-3 font-display text-lg font-extrabold text-slate-800">اللاعبون ({players.length}/2)</h3>
        <div className="space-y-2">
          {seats.map((p, i) => p ? (
            <div key={p.id} className="flex items-center gap-3 rounded-2xl bg-slate-50 p-2.5">
              <Avatar name={p.name} seat={p.seat} online={online.has(p.id)} />
              <div className="flex-1">
                <div className="font-bold text-slate-800">{p.name} {p.id === session.player_id && <span className="text-xs text-violet-500">(أنت)</span>}</div>
                <div className="text-xs text-slate-500">{online.has(p.id) ? 'متصل الآن' : 'غير متصل'}{room.host_id === p.id ? ' · صاحب الغرفة 👑' : ''}</div>
              </div>
            </div>
          ) : (
            <div key={i} className="flex items-center gap-3 rounded-2xl border-2 border-dashed border-slate-200 p-2.5 text-slate-400">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-slate-100"><Spinner small /></div>
              <span className="font-bold">بانتظار اللاعب الثاني…</span>
            </div>
          ))}
        </div>
      </Card>

      <Card className="mt-4 animate-rise space-y-4 [animation-delay:160ms]">
        <div className="flex items-center justify-between">
          <h3 className="font-display text-lg font-extrabold text-slate-800">الإعدادات</h3>
          {!isHost && <span className="text-xs text-slate-400">صاحب الغرفة يغيّرها</span>}
        </div>
        <div className="grid grid-cols-3 gap-2">
          {[5, 10, 15].map((n) => (
            <button key={n} disabled={!isHost} onClick={() => update({ rounds: n })}
              className={`rounded-2xl py-2.5 font-extrabold transition disabled:cursor-default ${room.total_rounds === n ? 'bg-violet-600 text-white' : 'bg-slate-100 text-slate-500'}`}>{n} جولات</button>
          ))}
        </div>
        <div>
          <div className="mb-1 flex justify-between text-sm font-bold text-slate-600"><span>⏱️ وقت الجولة</span><span className="text-violet-700">{sec} ثانية</span></div>
          <input type="range" min={30} max={180} step={15} disabled={!isHost} value={sec}
            onChange={(e) => setSec(+e.target.value)}
            onPointerUp={() => update({ seconds: sec })} onKeyUp={() => update({ seconds: sec })} onTouchEnd={() => update({ seconds: sec })}
            className="w-full accent-violet-600" />
        </div>
        <select disabled={!isHost} value={room.category} onChange={(e) => update({ category: e.target.value })}
          className="w-full rounded-2xl border-2 border-slate-200 bg-white px-3 py-3 font-bold text-slate-700 outline-none focus:border-violet-500">
          {CATEGORIES.map((c) => <option key={c.id} value={c.id}>{c.emoji} {c.label}</option>)}
        </select>
      </Card>

      <div className="mt-5 space-y-2">
        {isHost ? (
          <Btn variant="success" className="w-full py-4 text-xl" disabled={players.length < 2 || busy} onClick={start}>
            {busy ? <Spinner small /> : players.length < 2 ? 'بانتظار اللاعب الثاني…' : 'ابدأ اللعب! 🚀'}
          </Btn>
        ) : (
          <div className="rounded-2xl bg-white/70 p-4 text-center font-bold text-slate-500">بانتظار صاحب الغرفة ليبدأ اللعبة… ⏳</div>
        )}
        <button onClick={leave} className="w-full py-2 text-sm font-bold text-slate-400">مغادرة الغرفة</button>
      </div>
    </div>
  )
}
