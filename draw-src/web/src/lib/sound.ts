let ctx: AudioContext | null = null
let muted = false
try { muted = localStorage.getItem('dg_muted') === '1' } catch { /* */ }

export const isMuted = () => muted
export function setMuted(m: boolean) { muted = m; try { localStorage.setItem('dg_muted', m ? '1' : '0') } catch { /* */ } }

function tone(freq: number, dur: number, delay = 0, type: OscillatorType = 'sine', vol = 0.12) {
  if (muted) return
  try {
    ctx ??= new (window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext)()
    if (ctx.state === 'suspended') void ctx.resume()
    const o = ctx.createOscillator(), g = ctx.createGain()
    o.type = type; o.frequency.value = freq
    const t = ctx.currentTime + delay
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.02)
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur)
    o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur + 0.05)
  } catch { /* no audio */ }
}

export const sfx = {
  correct: () => { tone(523, 0.15); tone(659, 0.15, 0.1); tone(784, 0.3, 0.2) },
  close: () => { tone(440, 0.12, 0, 'triangle'); tone(554, 0.18, 0.1, 'triangle') },
  wrong: () => tone(220, 0.12, 0, 'triangle', 0.06),
  tick: () => tone(880, 0.06, 0, 'square', 0.04),
  start: () => { tone(392, 0.12); tone(523, 0.2, 0.12) },
  timeup: () => { tone(330, 0.2, 0, 'sawtooth', 0.06); tone(247, 0.35, 0.18, 'sawtooth', 0.06) },
  win: () => [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.25, i * 0.13)),
  message: () => tone(660, 0.05, 0, 'sine', 0.05),
}
