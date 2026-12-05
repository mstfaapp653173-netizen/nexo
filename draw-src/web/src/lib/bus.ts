// Tiny pub/sub that sits between the Supabase broadcast channel and the canvas.
export type DrawEvent =
  | { t: 's'; id: string; c: string; w: number; p: number[] }   // stroke start
  | { t: 'p'; id: string; p: number[] }                         // more points
  | { t: 'u'; id: string }                                      // undo
  | { t: 'c' }                                                  // clear
  | { t: 'req'; k: string }                                     // guesser asks for full picture
  | { t: 'full'; k: string; part: number; total: number; s: Stroke[] }

export interface Stroke { id: string; c: string; w: number; p: number[] }

type Fn = (e: DrawEvent) => void

export class DrawBus {
  private subs = new Set<Fn>()
  private readySubs = new Set<() => void>()
  sender: ((e: DrawEvent) => void) | null = null
  send(e: DrawEvent) { this.sender?.(e) }
  emit(e: DrawEvent) { this.subs.forEach((f) => f(e)) }
  on(f: Fn) { this.subs.add(f); return () => { this.subs.delete(f) } }
  // fired every time the realtime channel (re)connects
  onReady(f: () => void) { this.readySubs.add(f); return () => { this.readySubs.delete(f) } }
  ready() { this.readySubs.forEach((f) => f()) }
}
