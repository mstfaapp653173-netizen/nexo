import { useState } from 'react'
import { rpc, saveSession, getName, setName } from '../lib/api'
import { CATEGORIES } from '../lib/types'
import { Card, Btn, Logo, Spinner } from './ui'

export default function Home({ go }: { go: (p: string) => void }) {
  const [mode, setMode] = useState<'menu' | 'create' | 'join'>('menu')
  const [name, setN] = useState(getName())
  const [rounds, setRounds] = useState(5)
  const [seconds, setSeconds] = useState(90)
  const [category, setCategory] = useState('all')
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState<string | null>(null)

  const create = async () => {
    if (!name.trim()) { setErr('اكتب اسمك أولاً'); return }
    setBusy(true); setErr(null)
    try {
      setName(name.trim())
      const r = await rpc<{ code: string; player_id: string; token: string }>('dg_create_room', { p_name: name.trim(), p_rounds: rounds, p_seconds: seconds, p_category: category })
      saveSession({ code: r.code, player_id: r.player_id, token: r.token })
      go(`/room/${r.code}`)
    } catch (e) { setErr((e as Error).message) } finally { setBusy(false) }
  }

  const join = async () => {
    const c = code.trim().toUpperCase().replace(/[^A-Z0-9]/g, '')
    if (!name.trim()) { setErr('اكتب اسمك أولاً'); return }
    if (c.length < 4) { setErr('اكتب رمز الغرفة'); return }
    setBusy(true); setErr(null)
    try {
      setName(name.trim())
      const r = await rpc<{ code: string; player_id: string; token: string }>('dg_join_room', { p_code: c, p_name: name.trim() })
      saveSession({ code: r.code, player_id: r.player_id, token: r.token })
      go(`/room/${r.code}`)
    } catch (e) { setErr((e as Error).message) } finally { setBusy(false) }
  }

  const nameField = (
    <div>
      <label className="mb-1 block text-sm font-bold text-slate-600">اسمك</label>
      <input value={name} onChange={(e) => setN(e.target.value)} maxLength={20} placeholder="مثلاً: مصطفى"
        className="w-full rounded-2xl border-2 border-slate-200 bg-white px-4 py-3 text-lg outline-none transition focus:border-violet-500" />
    </div>
  )

  return (
    <div className="mx-auto flex min-h-[100dvh] max-w-md flex-col px-5 pb-10 pt-10">
      <Logo />

      {mode === 'menu' && (
        <div className="mt-8 animate-rise space-y-3">
          <Btn className="w-full py-4 text-xl" onClick={() => { setMode('create'); setErr(null) }}>✨ إنشاء غرفة</Btn>
          <Btn variant="secondary" className="w-full py-4 text-xl" onClick={() => { setMode('join'); setErr(null) }}>🔑 الانضمام إلى غرفة</Btn>

          <Card className="!mt-8">
            <h2 className="mb-3 font-display text-xl font-extrabold text-slate-800">كيف نلعب؟</h2>
            <ol className="space-y-3 text-[15px] leading-relaxed text-slate-600">
              {[
                ['🏠', 'أنشئ غرفة وأرسل الرابط أو الرمز لشريكك.'],
                ['🤫', 'الرسام يرى كلمة سرية، والآخر لا يراها.'],
                ['✏️', 'ارسم الكلمة بدون كتابة حروف أو أرقام!'],
                ['💬', 'المخمّن يكتب تخميناته في المحادثة.'],
                ['⚡', 'كلما خمّنت أسرع ربحت نقاطاً أكثر — والرسام أيضاً.'],
                ['🔄', 'تتبدل الأدوار كل جولة، والأعلى نقاطاً يفوز.'],
              ].map(([e, t]) => (
                <li key={t} className="flex gap-3"><span className="text-xl">{e}</span><span>{t}</span></li>
              ))}
            </ol>
          </Card>
        </div>
      )}

      {mode === 'create' && (
        <Card className="mt-8 animate-rise space-y-5">
          <h2 className="font-display text-2xl font-extrabold text-slate-800">غرفة جديدة</h2>
          {nameField}
          <div>
            <label className="mb-1.5 block text-sm font-bold text-slate-600">عدد الجولات</label>
            <div className="grid grid-cols-3 gap-2">
              {[5, 10, 15].map((n) => (
                <button key={n} onClick={() => setRounds(n)} className={`rounded-2xl py-3 text-lg font-extrabold transition ${rounds === n ? 'bg-violet-600 text-white shadow-lg shadow-violet-300' : 'bg-slate-100 text-slate-600'}`}>{n}</button>
              ))}
            </div>
          </div>
          <div>
            <label className="mb-1.5 flex justify-between text-sm font-bold text-slate-600"><span>وقت الجولة</span><span className="text-violet-700">{seconds} ثانية</span></label>
            <input type="range" min={30} max={180} step={15} value={seconds} onChange={(e) => setSeconds(+e.target.value)} className="w-full accent-violet-600" />
          </div>
          <div>
            <label className="mb-1.5 block text-sm font-bold text-slate-600">نوع الكلمات</label>
            <div className="grid grid-cols-2 gap-2">
              {CATEGORIES.map((c) => (
                <button key={c.id} onClick={() => setCategory(c.id)} className={`rounded-2xl px-3 py-2.5 text-sm font-bold transition ${category === c.id ? 'bg-fuchsia-500 text-white shadow-lg shadow-fuchsia-300' : 'bg-slate-100 text-slate-600'}`}>{c.emoji} {c.label}</button>
              ))}
            </div>
          </div>
          {err && <p className="font-bold text-rose-600">{err}</p>}
          <Btn className="w-full" onClick={create} disabled={busy}>{busy ? <Spinner small /> : 'إنشاء الغرفة 🚀'}</Btn>
          <button onClick={() => setMode('menu')} className="w-full text-sm font-bold text-slate-400">رجوع</button>
        </Card>
      )}

      {mode === 'join' && (
        <Card className="mt-8 animate-rise space-y-5">
          <h2 className="font-display text-2xl font-extrabold text-slate-800">انضم إلى غرفة</h2>
          {nameField}
          <div>
            <label className="mb-1 block text-sm font-bold text-slate-600">رمز الغرفة</label>
            <input value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} maxLength={6} dir="ltr" placeholder="ABCDE" autoCapitalize="characters"
              className="w-full rounded-2xl border-2 border-slate-200 bg-white px-4 py-3 text-center font-display text-3xl font-extrabold tracking-[0.3em] text-violet-700 outline-none transition focus:border-violet-500" />
          </div>
          {err && <p className="font-bold text-rose-600">{err}</p>}
          <Btn className="w-full" onClick={join} disabled={busy}>{busy ? <Spinner small /> : 'انضمام 🎨'}</Btn>
          <button onClick={() => setMode('menu')} className="w-full text-sm font-bold text-slate-400">رجوع</button>
        </Card>
      )}
    </div>
  )
}
