import { useCallback, useState } from 'react'

export function Card({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return <div className={`rounded-3xl bg-white/85 p-5 shadow-xl shadow-violet-900/10 ring-1 ring-white/60 backdrop-blur-xl ${className}`}>{children}</div>
}

type BtnProps = React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'secondary' | 'ghost' | 'success' }
export function Btn({ variant = 'primary', className = '', children, ...rest }: BtnProps) {
  const styles = {
    primary: 'bg-gradient-to-l from-violet-600 to-fuchsia-500 text-white shadow-lg shadow-fuchsia-500/30',
    success: 'bg-gradient-to-l from-emerald-500 to-teal-500 text-white shadow-lg shadow-emerald-500/30',
    secondary: 'bg-white text-violet-700 ring-2 ring-violet-200',
    ghost: 'bg-slate-100 text-slate-600',
  }[variant]
  return (
    <button {...rest} className={`inline-flex items-center justify-center gap-2 rounded-2xl px-5 py-3.5 text-lg font-extrabold transition active:scale-[0.97] disabled:opacity-50 disabled:active:scale-100 ${styles} ${className}`}>
      {children}
    </button>
  )
}

export function Spinner({ small }: { small?: boolean }) {
  return <span className={`inline-block animate-spin rounded-full border-[3px] border-current border-t-transparent ${small ? 'h-4 w-4' : 'h-9 w-9 text-violet-600'}`} />
}

export function Logo({ small }: { small?: boolean }) {
  return (
    <div className="flex flex-col items-center select-none">
      <div className={`relative ${small ? 'h-16 w-16' : 'h-24 w-24'} animate-float`}>
        <svg viewBox="0 0 120 120" className="h-full w-full drop-shadow-xl">
          <defs>
            <linearGradient id="lg1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#8b5cf6" /><stop offset="1" stopColor="#ec4899" /></linearGradient>
          </defs>
          <path d="M60 10c28 0 50 19 50 44 0 14-10 20-20 20h-9c-6 0-9 6-6 11 4 7-1 15-15 15C32 100 10 80 10 55S32 10 60 10z" fill="url(#lg1)" />
          <circle cx="38" cy="45" r="8" fill="#facc15" /><circle cx="60" cy="32" r="8" fill="#22c55e" />
          <circle cx="83" cy="44" r="8" fill="#38bdf8" /><circle cx="36" cy="70" r="8" fill="#fb7185" />
          <g transform="rotate(35 82 78)"><rect x="76" y="40" width="12" height="52" rx="3" fill="#fde68a" /><rect x="76" y="40" width="12" height="10" rx="3" fill="#f472b6" /><path d="M76 92h12l-6 12z" fill="#1f2937" /></g>
        </svg>
      </div>
      <h1 className={`mt-2 bg-gradient-to-l from-violet-700 via-fuchsia-600 to-orange-500 bg-clip-text font-display font-extrabold leading-tight text-transparent ${small ? 'text-3xl' : 'text-5xl'}`}>ارسم وخمّن</h1>
      {!small && <p className="font-display text-sm font-semibold tracking-widest text-violet-500/80" dir="ltr">DRAW & GUESS</p>}
    </div>
  )
}

export function Background() {
  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-gradient-to-br from-violet-100 via-rose-50 to-amber-50">
      <div className="absolute -right-24 -top-24 h-80 w-80 animate-blob rounded-full bg-fuchsia-300/40 blur-3xl" />
      <div className="absolute -left-20 top-1/3 h-72 w-72 animate-blob rounded-full bg-violet-300/40 blur-3xl [animation-delay:-5s]" />
      <div className="absolute -bottom-24 right-1/4 h-80 w-80 animate-blob rounded-full bg-amber-200/50 blur-3xl [animation-delay:-9s]" />
      <svg className="absolute inset-0 h-full w-full opacity-[0.06]"><defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.5" fill="#4c1d95" /></pattern></defs><rect width="100%" height="100%" fill="url(#dots)" /></svg>
    </div>
  )
}

export interface ToastMsg { id: number; text: string; tone: 'good' | 'warn' | 'bad' | 'info' }
export function useToasts() {
  const [toasts, set] = useState<ToastMsg[]>([])
  const push = useCallback((text: string, tone: ToastMsg['tone'] = 'info') => {
    const id = Date.now() + Math.random()
    set((t) => [...t.slice(-2), { id, text, tone }])
    setTimeout(() => set((t) => t.filter((x) => x.id !== id)), 2200)
  }, [])
  const view = (
    <div className="pointer-events-none fixed inset-x-0 top-14 z-50 flex flex-col items-center gap-2 px-4">
      {toasts.map((t) => (
        <div key={t.id} className={`animate-pop rounded-2xl px-5 py-2.5 text-base font-extrabold text-white shadow-xl ${
          { good: 'bg-emerald-500', warn: 'bg-amber-500', bad: 'bg-rose-500', info: 'bg-slate-800' }[t.tone]}`}>{t.text}</div>
      ))}
    </div>
  )
  return { push, view }
}

export function Avatar({ name, seat, online }: { name: string; seat: number; online?: boolean }) {
  const bg = seat === 1 ? 'from-violet-500 to-fuchsia-500' : 'from-orange-400 to-rose-500'
  return (
    <div className="relative shrink-0">
      <div className={`flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br ${bg} font-display text-xl font-extrabold text-white shadow-md`}>{name.trim().charAt(0) || '؟'}</div>
      {online !== undefined && <span className={`absolute -bottom-0.5 -left-0.5 h-3.5 w-3.5 rounded-full border-2 border-white ${online ? 'bg-emerald-500' : 'bg-slate-300'}`} />}
    </div>
  )
}
