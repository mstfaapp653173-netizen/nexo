import { createClient, SupabaseClient } from '@supabase/supabase-js'

declare global {
  interface Window { DG_CONFIG?: { SUPABASE_URL?: string; SUPABASE_ANON_KEY?: string } }
}

const url = (window.DG_CONFIG?.SUPABASE_URL || import.meta.env.VITE_SUPABASE_URL || '').trim()
const key = (window.DG_CONFIG?.SUPABASE_ANON_KEY || import.meta.env.VITE_SUPABASE_ANON_KEY || '').trim()

export const configured = Boolean(url && key)

export const supabase: SupabaseClient = configured
  ? createClient(url, key, {
      auth: { persistSession: false, autoRefreshToken: false },
      realtime: { params: { eventsPerSecond: 40 }, heartbeatIntervalMs: 15000 },
    })
  : (null as unknown as SupabaseClient)
