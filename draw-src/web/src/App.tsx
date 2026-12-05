import { useEffect, useState } from 'react'
import { configured } from './lib/supabase'
import Home from './components/Home'
import Room from './components/Room'
import { Background, Card, Logo } from './components/ui'

const parse = () => {
  const h = location.hash.replace(/^#/, '') || '/'
  const m = h.match(/^\/room\/([A-Za-z0-9]{4,8})/)
  return m ? { page: 'room' as const, code: m[1].toUpperCase() } : { page: 'home' as const, code: '' }
}

export default function App() {
  const [route, setRoute] = useState(parse)
  useEffect(() => {
    const f = () => setRoute(parse())
    window.addEventListener('hashchange', f)
    return () => window.removeEventListener('hashchange', f)
  }, [])
  const go = (p: string) => { location.hash = p }

  return (
    <>
      <Background />
      {!configured ? <Setup /> : route.page === 'room' ? <Room key={route.code} code={route.code} go={go} /> : <Home go={go} />}
    </>
  )
}

function Setup() {
  return (
    <div className="mx-auto flex min-h-[100dvh] max-w-md flex-col items-center justify-center p-5">
      <Logo small />
      <Card className="mt-6 w-full text-center">
        <div className="text-4xl">🛠️</div>
        <h2 className="mt-2 font-display text-xl font-extrabold">اللعبة بحاجة لربط قاعدة البيانات</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-500">ضع رابط Supabase ومفتاح anon داخل الملف <b dir="ltr">config.js</b> بجانب هذه الصفحة، ثم أعد تحميلها.</p>
      </Card>
    </div>
  )
}
