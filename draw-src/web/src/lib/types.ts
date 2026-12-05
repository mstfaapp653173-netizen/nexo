export type Status = 'lobby' | 'drawing' | 'round_end' | 'finished'

export interface Room {
  id: string
  code: string
  status: Status
  host_id: string | null
  total_rounds: number
  round_seconds: number
  category: string
  round_no: number
  drawer_id: string | null
  round_started_at: string | null
  ends_at: string | null
  next_at: string | null
  word_hint: string | null
  word_changes: number
  last_word: string | null
  last_result: RoundResult | null
  updated_at: string
}

export interface RoundResult {
  guessed: boolean
  word: string
  guesser_id: string | null
  guesser_points: number
  drawer_id: string
  drawer_points: number
  ms: number | null
}

export interface Player {
  id: string
  room_id: string
  name: string
  seat: number
  score: number
  correct_count: number
  drawings_guessed: number
  rounds_drawn: number
  total_guess_ms: number
  best_guess_ms: number | null
  guesses_made: number
}

export interface Message {
  id: number
  room_id: string
  player_id: string | null
  kind: 'chat' | 'guess' | 'close' | 'correct' | 'system'
  body: string
  round_no: number | null
  created_at: string
}

export const CATEGORIES: { id: string; label: string; emoji: string }[] = [
  { id: 'all', label: 'الكل (منوّع)', emoji: '🎲' },
  { id: 'easy', label: 'سهل', emoji: '🙂' },
  { id: 'medium', label: 'متوسط', emoji: '🤔' },
  { id: 'hard', label: 'صعب', emoji: '🧠' },
  { id: 'funny', label: 'مضحك', emoji: '😂' },
  { id: 'things_animals', label: 'أشياء وحيوانات', emoji: '🦁' },
  { id: 'movies', label: 'أفلام وشخصيات', emoji: '🎬' },
  { id: 'actions', label: 'أفعال ومواقف', emoji: '🏃' },
]

export const catLabel = (id: string) => CATEGORIES.find((c) => c.id === id)?.label ?? id
