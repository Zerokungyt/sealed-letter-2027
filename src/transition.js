// All layers share one time axis. Mirroring the delays as well as the
// easing lets the return follow the same path, with the timer leaving first.
const end = 1300
const ease = 'cubic-bezier(.42, 0, .24, 1)'

export async function moveEnvelope(envelope, waiting, reverse, motion) {
  if (motion.reduced || !envelope.animate) return

  function play(element, start, duration, frames) {
    return element.animate(frames, {
      duration,
      delay: reverse ? end - start - duration : start,
      direction: reverse ? 'reverse' : 'normal',
      easing: ease,
      fill: 'both',
    })
  }

  const fadeIn = [{opacity:0}, {opacity:1}]
  const tracks = [
    play(envelope, 0, 900, [
      {transform:'translateY(0)'}, {transform:'var(--lowered)'},
    ]),
    play(envelope.querySelector('#prompt'), 0, 190, [{opacity:1}, {opacity:0}]),
    play(waiting.querySelector('#year'), 0, 900, [
      {transform:'translateY(5.5svh)'}, {transform:'translateY(0)'},
    ]),
    play(waiting.querySelector('#details'), 900, 300, fadeIn),
    play(waiting.querySelector('#return'), 1060, 240, fadeIn),
  ]
  const finish = () => tracks.forEach(track => track.finish())
  motion.addEventListener('change', finish, {once:true})
  await Promise.all(tracks.map(track => track.finished))
  motion.removeEventListener('change', finish)
  tracks.forEach(track => track.cancel())
}
