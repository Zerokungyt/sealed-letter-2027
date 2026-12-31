import { MIDNIGHT } from './clock.js'

// Imported only in local development. Each navigation starts the rehearsal afresh.
export function localClock(seal) {
  const seconds = new URLSearchParams(location.search).get('qa-seconds')
  if (seconds === null || !/^-?\d{1,8}$/.test(seconds)) return Date.now
  const initial = MIDNIGHT - Number(seconds) * 1000
  // Register before the normal seal handler so its first refresh uses the tap
  // as time zero. Returning to the envelope must not restart the rehearsal.
  let start = Number(seconds) === 10 ? null : Date.now()
  if (start === null) {
    seal.addEventListener('click', () => { start = Date.now() }, {once:true})
  }
  return () => start === null ? initial : initial + (Date.now() - start)
}
