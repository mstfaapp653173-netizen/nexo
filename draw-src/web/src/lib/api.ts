import { supabase } from './supabase'

const ERRORS: Record<string, string> = {
  room_not_found: 'الغرفة غير موجودة، تأكد من الرمز',
  room_full: 'الغرفة ممتلئة (لاعبان فقط)',
  name_required: 'اكتب اسمك أولاً',
  need_two_players: 'ننتظر انضمام اللاعب الثاني',
  game_running: 'اللعبة جارية بالفعل',
  unauthorized: 'انتهت جلستك في هذه الغرفة',
  not_drawer: 'لست الرسام في هذه الجولة',
  no_changes_left: 'يمكن تغيير الكلمة مرة واحدة فقط',
}

export class ApiError extends Error {
  code: string
  constructor(code: string, msg: string) { super(msg); this.code = code }
}

export async function rpc<T = unknown>(fn: string, args: Record<string, unknown> = {}): Promise<T> {
  const { data, error } = await supabase.rpc(fn, args)
  if (error) {
    const code = Object.keys(ERRORS).find((k) => error.message?.includes(k)) ?? 'network'
    throw new ApiError(code, ERRORS[code] ?? 'تعذّر الاتصال بالخادم، تحقق من الإنترنت')
  }
  return data as T
}

// ---- local session (token per room) ----
export interface Session { code: string; player_id: string; token: string }
const KEY = 'dg_sessions_v1'

function all(): Record<string, Session> {
  try { return JSON.parse(localStorage.getItem(KEY) || '{}') } catch { return {} }
}
export function getSession(code: string): Session | null {
  return all()[code.toUpperCase()] ?? null
}
export function saveSession(s: Session) {
  try { const a = all(); a[s.code.toUpperCase()] = s; localStorage.setItem(KEY, JSON.stringify(a)) } catch { /* private mode */ }
}
export function dropSession(code: string) {
  try { const a = all(); delete a[code.toUpperCase()]; localStorage.setItem(KEY, JSON.stringify(a)) } catch { /* */ }
}
export function getName(): string { try { return localStorage.getItem('dg_name') || '' } catch { return '' } }
export function setName(n: string) { try { localStorage.setItem('dg_name', n) } catch { /* */ } }

// ---- server clock offset ----
let offset = 0
export async function syncClock() {
  try {
    const t0 = Date.now()
    const now = await rpc<string>('dg_now')
    const t1 = Date.now()
    offset = new Date(now).getTime() - (t0 + t1) / 2
  } catch { /* keep previous */ }
}
export const serverNow = () => Date.now() + offset
