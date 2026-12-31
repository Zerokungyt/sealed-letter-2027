export const MIDNIGHT = Date.parse('2027-01-01T00:00:00+07:00')

export function remaining(now) {
  const seconds = Math.max(0, Math.ceil((MIDNIGHT - now) / 1000))
  return [
    Math.floor(seconds / 3600),
    Math.floor(seconds / 60) % 60,
    seconds % 60,
  ].map(n => String(n).padStart(2, '0'))
}

export function watchClock(now, paint) {
  let timer
  const events = new AbortController()
  function refresh() {
    clearTimeout(timer)
    const ms = now()
    paint(remaining(ms), ms >= MIDNIGHT)
    if (ms < MIDNIGHT) timer = setTimeout(refresh, 1000 - (ms % 1000))
  }
  refresh()
  for (const event of ['pageshow', 'focus', 'visibilitychange']) {
    const target = event === 'visibilitychange' ? document : window
    target.addEventListener(event, refresh, { signal: events.signal })
  }
  return {
    refresh,
    stop() {
      clearTimeout(timer)
      events.abort()
    },
  }
}
