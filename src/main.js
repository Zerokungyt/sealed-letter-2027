import { watchClock, MIDNIGHT } from './clock.js'
import { year } from './year.js'
import { moveEnvelope } from './transition.js'
import { reveal } from './reveal.js'

const find = selector => document.querySelector(selector)
const main = find('main')
const envelope = find('.envelope')
const seal = find('#seal')
const invitation = find('#invitation')
const wait = find('#waiting')
const back = find('#return')
const systemMotion = matchMedia('(prefers-reduced-motion: reduce)')
const motionButton = find('#motion-option')
const motion = new EventTarget()
motion.reduced = false

// The wax seal plays the complete sequence on request. Offer an explicit
// lower-motion choice before that gesture, and allow Escape during playback.
function setReduced(reduced) {
  motionButton.hidden = !systemMotion.matches && !reduced
  motionButton.textContent = reduced ? 'เปิดภาพเคลื่อนไหว' : 'ลดการเคลื่อนไหว'
  main.classList.toggle('reduced', reduced)
  if (motion.reduced === reduced) return
  motion.reduced = reduced
  if (reduced) motion.dispatchEvent(new Event('change'))
}
setReduced(false)
motionButton.addEventListener('click', () => setReduced(!motion.reduced))
systemMotion.addEventListener('change', event => setReduced(event.matches))
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') setReduced(true)
})

const fields = document.querySelectorAll('#countdown strong')
const status = find('[role=status]')
find('#year').innerHTML = year()
history.scrollRestoration = 'manual'

let now = Date.now
if (import.meta.env.DEV && ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname)) {
  const { localClock } = await import('./qa-clock.js')
  now = localClock(seal)
}

const clock = watchClock(now, (values, ready) => {
  fields.forEach((field, i) => {
    if (field.textContent !== values[i]) field.textContent = values[i]
  })
  find('.until').inert = ready
  invitation.inert = !ready
  if (ready !== Boolean(status.textContent)) {
    status.textContent = ready ? 'ถึงเวลาเปิดจดหมายแล้ว' : ''
  }
})

async function lowerEnvelope() {
  main.dataset.state = 'lowering'
  envelope.inert = true
  await moveEnvelope(envelope, wait, false, motion)
  main.dataset.state = 'waiting'
  wait.inert = false
  back.focus({preventScroll:true})
}

function restoreSeal() {
  main.dataset.state = 'sealed'
  envelope.inert = false
  seal.disabled = false
  find('#prompt').hidden = false
  seal.focus({preventScroll:true})
}

async function raiseEnvelope(open) {
  if (main.dataset.state !== 'waiting') return
  main.dataset.state = 'returning'
  wait.inert = true
  find('#prompt').hidden = open
  await moveEnvelope(envelope, wait, true, motion)
  if (open) return openLetter()
  restoreSeal()
}

back.addEventListener('click', () => raiseEnvelope(false))
invitation.addEventListener('click', () => {
  if (now() < MIDNIGHT) return clock.refresh()
  raiseEnvelope(true)
})
seal.addEventListener('click', () => {
  if (main.dataset.state !== 'sealed') return
  if (now() < MIDNIGHT) {
    clock.refresh()
    return lowerEnvelope()
  }
  openLetter()
})

async function openLetter() {
  // Lock before fetching. The clock can change during a return or a request.
  main.dataset.state = 'loading'
  seal.disabled = true
  envelope.inert = false
  let makeLetter
  try {
    if (now() >= MIDNIGHT) ({makeLetter} = await import('./letter.js'))
  } catch {
    find('#prompt').textContent = 'โหลดจดหมายไม่สำเร็จ แตะตราครั่งเพื่อลองอีกครั้ง'
  }
  if (!makeLetter || now() < MIDNIGHT) {
    restoreSeal()
    return clock.refresh()
  }
  clock.stop()
  status.textContent = ''
  wait.hidden = true
  main.dataset.state = 'opening'
  const letter = makeLetter()
  envelope.append(letter)
  try {
    if (!motion.reduced && letter.animate) await reveal(letter, motion)
  } finally {
    main.dataset.state = 'open'
    letter.inert = false
    find('#title').focus({preventScroll:true})
  }
}
