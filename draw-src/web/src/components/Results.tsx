import { useEffect, useState } from 'react'
import { rpc, type Session } from '../lib/api'
import type { Room, Player } from '../lib/types'
import { sfx } from '../lib/sound'
import { celebrate } from './Game'
import { Avatar, Btn, Card, Spinner, useToasts } from './ui'

interface Props { room: Room; players: Player[]; session: Session; online: Set<string>; code: string; leave: () => void; go: (p: string) => void }

export default function Results({ room, players, session, online, code, leave, go }: Props) {
  const [busy, setBusy] = useState(false)
  const { push, view } = useToasts()
  const sorted = [...players].sort((a, b) => b.score - a.score)
  const tie = sorted.length === 2 && sorted[0].score === sorted[1].score
  const winner = tie ? null : sorted[0]
  const iWon = winner?.id === session.player_id

  useEffect(() => { celebrate(); sfx.win() }, [])

  const again = async () => {
    setBusy(true)
    try { await rpc('dg_start_game', { p_code: code, p_token: session.token }) } catch (e) { push((e as Error).message, 'bad') } finally { setBusy(false) }
  }

  const fmt = (ms: number | null) => (ms == null ? '—' : `${(ms / 1000).toFixed(1)} ث`)

  return (
    <div className="mx-auto flex min-h-[100dvh] max-w-md flex-col px-5 pb-8 pt-8">
      {view}
      <div className="animate-pop text-center">
        <div className="text-7xl">{tie ? '🤝' : '🏆'}</div>
        <h1 className="mt-2 font-display text-3xl font-extrabold text-slate-800">{tie ? 'تعادل!' : `الفائز: ${winner?.name}`}</h1>
        <p className="mt-1 font-bold text-violet-600">{tie ? 'فريق واحد 💜' : iWon ? 'مبروك! أنت البطل 👑' : 'مباراة رائعة! الجولة القادمة لك 💪'}</p>
        <p className="mt-1 text-sm text-slate-400">{room.total_rounds} جولات</p>
      </div>

      <div className="mt-6 space-y-3">
        {sorted.map((p, i) => {
          const avg = p.correct_count ? p.total_guess_ms / p.correct_count : null
          return (
            <Card key={p.id} className={`animate-rise ${i === 0 && !tie ? 'ring-2 ring-amber-400' : ''}`}>
              <div className="flex items-center gap-3">
                <Avatar name={p.name} seat={p.seat} online={online.has(p.id)} />
                <div className="flex-1">
                  <div className="font-extrabold text-slate-800">{i === 0 && !tie ? '🥇 ' : '🥈 '}{p.name}{p.id === session.player_id ? ' (أنت)' : ''}</div>
                  <div className="text-xs text-slate-400">مجموع النقاط</div>
                </div>
                <div className="font-display text-4xl font-extrabold text-violet-700">{p.score}</div>
              </div>
              <div className="mt-3 grid grid-cols-3 gap-2 text-center">
                <Stat v={p.correct_count} l="إجابات صحيحة" />
                <Stat v={`${p.drawings_guessed}/${p.rounds_drawn}`} l="رسومات خُمّنت" />
                <Stat v={p.guesses_made} l="محاولات تخمين" />
                <Stat v={fmt(avg)} l="متوسط الوقت" />
                <Stat v={fmt(p.best_guess_ms)} l="أسرع تخمين" />
                <Stat v={p.guesses_made ? `${Math.round((p.correct_count / p.guesses_made) * 100)}%` : '—'} l="دقة التخمين" />
              </div>
            </Card>
          )
        })}
      </div>

      <div className="mt-6 space-y-2">
        <Btn variant="success" className="w-full py-4 text-xl" onClick={again} disabled={busy || players.length < 2}>
          {busy ? <Spinner small /> : players.length < 2 ? 'اللاعب الآخر غادر' : '🔁 العب مرة أخرى'}
        </Btn>
        <Btn variant="secondary" className="w-full" onClick={leave}>🏠 الصفحة الرئيسية</Btn>
      </div>
    </div>
  )
}

function Stat({ v, l }: { v: string | number; l: string }) {
  return (
    <div className="rounded-2xl bg-slate-50 px-1 py-2">
      <div className="font-display text-lg font-extrabold text-slate-800">{v}</div>
      <div className="text-[11px] font-bold text-slate-400">{l}</div>
    </div>
  )
}
