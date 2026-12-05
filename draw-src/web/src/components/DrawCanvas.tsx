import { useCallback, useEffect, useRef, useState } from 'react'
import type { DrawBus, DrawEvent, Stroke } from '../lib/bus'

const W = 1000, H = 750 // logical coordinate space (4:3)
const COLORS = ['#111827', '#ef4444', '#f97316', '#facc15', '#22c55e', '#14b8a6', '#3b82f6', '#8b5cf6', '#ec4899', '#a16207', '#9ca3af', '#ffffff']
const SIZES = [4, 9, 16, 28]
const ERASER = '#ffffff'

interface Props { bus: DrawBus; isDrawer: boolean; roundKey: string; storageKey: string }

const uid = () => Math.random().toString(36).slice(2, 9)

export default function DrawCanvas({ bus, isDrawer, roundKey, storageKey }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const wrapRef = useRef<HTMLDivElement>(null)
  const strokes = useRef<Stroke[]>([])
  const current = useRef<Stroke | null>(null)
  const pending = useRef<number[]>([])
  const flushTimer = useRef<number | null>(null)
  const partial = useRef<{ k: string; parts: Stroke[][]; got: number } | null>(null)
  const roundRef = useRef(roundKey)
  const [color, setColor] = useState(COLORS[0])
  const [size, setSize] = useState(1)
  const [eraser, setEraser] = useState(false)
  const [count, setCount] = useState(0) // to refresh undo/clear button state
  const [empty, setEmpty] = useState(true)

  const scale = () => (canvasRef.current ? canvasRef.current.width / W : 1)

  const drawStroke = (ctx: CanvasRenderingContext2D, s: Stroke, k: number) => {
    const p = s.p
    if (p.length < 2) return
    ctx.strokeStyle = s.c; ctx.fillStyle = s.c; ctx.lineWidth = s.w * k
    if (p.length === 2) { ctx.beginPath(); ctx.arc(p[0] * k, p[1] * k, (s.w * k) / 2, 0, Math.PI * 2); ctx.fill(); return }
    ctx.beginPath(); ctx.moveTo(p[0] * k, p[1] * k)
    for (let i = 2; i < p.length - 2; i += 2) {
      const mx = (p[i] + p[i + 2]) / 2, my = (p[i + 1] + p[i + 3]) / 2
      ctx.quadraticCurveTo(p[i] * k, p[i + 1] * k, mx * k, my * k)
    }
    ctx.lineTo(p[p.length - 2] * k, p[p.length - 1] * k); ctx.stroke()
  }

  const redraw = useCallback(() => {
    const c = canvasRef.current; if (!c) return
    const ctx = c.getContext('2d')!; const k = scale()
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, c.width, c.height)
    ctx.lineCap = 'round'; ctx.lineJoin = 'round'
    for (const s of strokes.current) drawStroke(ctx, s, k)
    setEmpty(strokes.current.length === 0)
  }, [])

  const drawSegment = (s: Stroke, from: number) => {
    const c = canvasRef.current; if (!c) return
    const ctx = c.getContext('2d')!; const k = scale()
    ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = s.c; ctx.fillStyle = s.c; ctx.lineWidth = s.w * k
    const p = s.p
    if (from === 0) { ctx.beginPath(); ctx.arc(p[0] * k, p[1] * k, (s.w * k) / 2, 0, Math.PI * 2); ctx.fill(); from = 2 }
    if (p.length <= from) return
    ctx.beginPath(); ctx.moveTo(p[from - 2] * k, p[from - 1] * k)
    for (let i = from; i < p.length; i += 2) ctx.lineTo(p[i] * k, p[i + 1] * k)
    ctx.stroke()
    setEmpty(false)
  }

  // ---- persistence (drawer survives reloads) ----
  const persist = () => { try { localStorage.setItem(storageKey, JSON.stringify(strokes.current)) } catch { /* quota */ } }

  // ---- resize with devicePixelRatio ----
  useEffect(() => {
    const resize = () => {
      const c = canvasRef.current, wrap = wrapRef.current; if (!c || !wrap) return
      const dpr = Math.min(window.devicePixelRatio || 1, 2.5)
      const w = wrap.clientWidth
      c.width = Math.round(w * dpr); c.height = Math.round((w * H / W) * dpr)
      redraw()
    }
    resize()
    const ro = new ResizeObserver(resize); if (wrapRef.current) ro.observe(wrapRef.current)
    return () => ro.disconnect()
  }, [redraw])

  // ---- new round: reset (drawer restores its own saved picture) ----
  useEffect(() => {
    roundRef.current = roundKey
    strokes.current = []; current.current = null; partial.current = null
    if (isDrawer) {
      try { const saved = localStorage.getItem(storageKey); if (saved) strokes.current = JSON.parse(saved) } catch { /* */ }
    }
    redraw(); setCount((n) => n + 1)
    if (!isDrawer) bus.send({ t: 'req', k: roundKey })
  }, [roundKey, isDrawer, storageKey, bus, redraw])

  const sendFull = useCallback(() => {
    // split into chunks so a big drawing never exceeds the realtime payload limit
    const chunks: Stroke[][] = []; let cur: Stroke[] = []; let size = 0
    for (const s of strokes.current) {
      cur.push(s); size += s.p.length
      if (size > 12000) { chunks.push(cur); cur = []; size = 0 }
    }
    chunks.push(cur)
    chunks.forEach((s, i) => bus.send({ t: 'full', k: roundRef.current, part: i, total: chunks.length, s }))
  }, [bus])

  // ---- incoming events ----
  useEffect(() => {
    const off = bus.on((e: DrawEvent) => {
      if (isDrawer) {
        if (e.t === 'req' && e.k === roundRef.current) sendFull()
        return
      }
      switch (e.t) {
        case 's': {
          const s: Stroke = { id: e.id, c: e.c, w: e.w, p: [...e.p] }
          strokes.current.push(s); drawSegment(s, 0); break
        }
        case 'p': {
          const s = strokes.current.find((x) => x.id === e.id)
          if (!s) { bus.send({ t: 'req', k: roundRef.current }); break }
          const from = s.p.length; s.p.push(...e.p); drawSegment(s, from); break
        }
        case 'u': strokes.current = strokes.current.filter((x) => x.id !== e.id); redraw(); break
        case 'c': strokes.current = []; redraw(); break
        case 'full': {
          if (e.k !== roundRef.current) break
          if (!partial.current || partial.current.k !== e.k || partial.current.parts.length !== e.total)
            partial.current = { k: e.k, parts: new Array(e.total).fill(null), got: 0 }
          const pr = partial.current
          if (!pr.parts[e.part]) { pr.parts[e.part] = e.s; pr.got++ }
          if (pr.got === e.total) { strokes.current = pr.parts.flat(); partial.current = null; redraw() }
          break
        }
      }
    })
    const offReady = bus.onReady(() => {
      if (isDrawer) sendFull()
      else bus.send({ t: 'req', k: roundRef.current })
    })
    return () => { off(); offReady() }
  }, [bus, isDrawer, redraw, sendFull])

  // ---- drawing input (pointer events cover mouse, touch and stylus) ----
  const toLogical = (ev: { clientX: number; clientY: number }) => {
    const r = canvasRef.current!.getBoundingClientRect()
    const x = Math.round(((ev.clientX - r.left) / r.width) * W)
    const y = Math.round(((ev.clientY - r.top) / r.height) * H)
    return [Math.max(0, Math.min(W, x)), Math.max(0, Math.min(H, y))]
  }

  const flush = () => {
    flushTimer.current = null
    const s = current.current
    if (s && pending.current.length) { bus.send({ t: 'p', id: s.id, p: pending.current }); pending.current = [] }
  }

  const onDown = (ev: React.PointerEvent) => {
    if (!isDrawer) return
    ev.preventDefault()
    canvasRef.current!.setPointerCapture(ev.pointerId)
    const [x, y] = toLogical(ev)
    const s: Stroke = { id: uid(), c: eraser ? ERASER : color, w: eraser ? SIZES[size] * 2.2 : SIZES[size], p: [x, y] }
    current.current = s; strokes.current.push(s); pending.current = []
    drawSegment(s, 0)
    bus.send({ t: 's', id: s.id, c: s.c, w: s.w, p: [x, y] })
  }

  const onMove = (ev: React.PointerEvent) => {
    const s = current.current; if (!isDrawer || !s) return
    const native = ev.nativeEvent as PointerEvent
    const evs = typeof native.getCoalescedEvents === 'function' ? native.getCoalescedEvents() : [native]
    const from = s.p.length
    for (const e of evs.length ? evs : [native]) {
      const [x, y] = toLogical(e)
      const lx = s.p[s.p.length - 2], ly = s.p[s.p.length - 1]
      if (Math.abs(x - lx) + Math.abs(y - ly) < 2) continue // drop near-duplicate points
      s.p.push(x, y); pending.current.push(x, y)
    }
    if (s.p.length > from) drawSegment(s, from)
    if (!flushTimer.current) flushTimer.current = window.setTimeout(flush, 33)
  }

  const onUp = () => {
    if (!current.current) return
    if (flushTimer.current) { clearTimeout(flushTimer.current) }
    flush(); current.current = null
    redraw() // re-render the finished stroke smoothed
    persist(); setCount((n) => n + 1)
  }

  const undo = () => {
    const s = strokes.current.pop(); if (!s) return
    redraw(); bus.send({ t: 'u', id: s.id }); persist(); setCount((n) => n + 1)
  }
  const clear = () => {
    if (!strokes.current.length) return
    strokes.current = []; redraw(); bus.send({ t: 'c' }); persist(); setCount((n) => n + 1)
  }

  void count
  return (
    <div className="w-full">
      <div ref={wrapRef} className="relative w-full overflow-hidden rounded-2xl bg-white shadow-lg ring-1 ring-black/5">
        <canvas
          ref={canvasRef}
          className={`block w-full touch-none select-none ${isDrawer ? (eraser ? 'cursor-cell' : 'cursor-crosshair') : 'cursor-default'}`}
          style={{ aspectRatio: `${W} / ${H}` }}
          onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onPointerLeave={(e) => { if (e.buttons === 0) onUp() }}
        />
        {empty && !isDrawer && (
          <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-slate-400">
            <div className="animate-float text-4xl">✏️</div>
            <p className="mt-2 text-sm font-medium">انتظر… الرسام يفكّر</p>
          </div>
        )}
        {empty && isDrawer && (
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center text-sm font-medium text-slate-300">ارسم هنا بإصبعك أو بالماوس</div>
        )}
      </div>

      {isDrawer && (
        <div className="mt-2 rounded-2xl bg-white/80 p-2 shadow-md ring-1 ring-black/5 backdrop-blur">
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 [scrollbar-width:none]">
            {COLORS.map((c) => (
              <button key={c} aria-label={`لون ${c}`} onClick={() => { setColor(c); setEraser(false) }}
                className={`h-8 w-8 shrink-0 rounded-full border-2 transition-transform ${!eraser && color === c ? 'scale-110 border-violet-600 ring-2 ring-violet-300' : 'border-slate-200'}`}
                style={{ background: c }} />
            ))}
          </div>
          <div className="mt-1.5 flex items-center justify-between gap-2">
            <div className="flex items-center gap-1">
              {SIZES.map((s, i) => (
                <button key={s} aria-label={`حجم ${i + 1}`} onClick={() => setSize(i)}
                  className={`flex h-9 w-9 items-center justify-center rounded-xl transition ${size === i ? 'bg-violet-100 ring-2 ring-violet-400' : 'bg-slate-100'}`}>
                  <span className="rounded-full bg-slate-800" style={{ width: Math.max(4, s * 0.8), height: Math.max(4, s * 0.8) }} />
                </button>
              ))}
            </div>
            <div className="flex items-center gap-1">
              <ToolBtn active={!eraser} onClick={() => setEraser(false)} label="قلم">✏️</ToolBtn>
              <ToolBtn active={eraser} onClick={() => setEraser(true)} label="ممحاة">🧽</ToolBtn>
              <ToolBtn onClick={undo} label="تراجع" disabled={!strokes.current.length}>↩️</ToolBtn>
              <ToolBtn onClick={clear} label="مسح الكل" disabled={!strokes.current.length}>🗑️</ToolBtn>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function ToolBtn({ children, onClick, active, label, disabled }: { children: React.ReactNode; onClick: () => void; active?: boolean; label: string; disabled?: boolean }) {
  return (
    <button onClick={onClick} disabled={disabled} title={label} aria-label={label}
      className={`flex h-9 w-9 items-center justify-center rounded-xl text-lg transition active:scale-90 disabled:opacity-30 ${active ? 'bg-violet-600 shadow-md shadow-violet-300' : 'bg-slate-100'}`}>
      {children}
    </button>
  )
}
