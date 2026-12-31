import { celebrate } from './fireworks.js'

const glide = 'cubic-bezier(.42,0,.25,1)'
const release = 'cubic-bezier(.18,.68,.2,1)'

// A single timeline keeps the moving pocket and the sheet registered.
// Times are milliseconds from the start of the opening gesture.
export async function reveal(letter, motion) {
  const envelope = letter.parentElement
  const {width, height} = envelope.getBoundingClientRect()
  const offset = parseFloat(getComputedStyle(envelope).top)
  const scale = width * .86 / letter.offsetWidth
  const extra = Math.max(0, (letter.offsetHeight + 36 - envelope.parentElement.clientHeight)/2)
  const tracks = []
  function track(selector, start, duration, frames, easing = glide) {
    const el = selector === '.letter' ? letter : envelope.querySelector(selector)
    const animation = el.animate(frames, { delay:start, duration, easing, fill:'both' })
    tracks.push(animation)
  }

  const lift = [
    [0, 0], [470, -.10], [1550, .20], [1920, .20],
    [2780, .78], [3790, .53], [4540, .43],
  ].map(([time, y]) => ({
    offset:time/4540, easing:glide, transform:`translateY(${y * height}px)`,
  }))
  for (const layer of ['.back', '.front', '.lid']) {
    track(layer, 0, 4540, lift, 'linear')
    track(layer, 2900, 1640, [{opacity:1}, {opacity:.24}])
  }
  track('#prompt', 0, 280, [{opacity:1}, {opacity:0}])
  track('#seal', 0, 1150, [
    {transform:'translateY(0) scale(1)', easing:glide},
    {transform:`translateY(${-.10*height}px) scale(1.03) rotate(-4deg)`, offset:.41, easing:release},
    {transform:`translateY(${-.14*height}px) scale(1.21) rotate(-14deg)`, opacity:1, offset:.61},
    {transform:`translate(16%, ${.28*height}px) scale(.93) rotate(24deg)`, opacity:0},
  ], 'linear')
  track('.hinge', 775, 1110, [
    {transform:'rotateX(0deg)'}, {transform:'rotateX(180deg)'},
  ])
  // Move the flap behind the pocket as it passes edge-on.
  track('.lid', 1250, 1, [{zIndex:4}, {zIndex:0}])
  track('.lid', 950, 3530, [
    {filter:'drop-shadow(2px 8px 5px #50382242)'}, {filter:'blur(0px)',offset:.18},
    {filter:'blur(0px)',offset:.55,easing:glide}, {filter:'blur(10px)'},
  ], 'linear')
  for (const layer of ['.back', '.front']) {
    track(layer, 2900, 1580, [{filter:'blur(0px)'}, {filter:'blur(10px)'}], glide)
  }

  const path = [
    [0, .24, scale, 0], [740, -.34, scale, -2.3], [1090, -.22, scale, -1.2],
    [1410, -.21, scale, -1], [1980, 0, 1, .22], [2380, .01, 1.012, .1], [2820, 0, 1, 0],
  ].map(([time, y, size, tilt]) => ({
    offset:time/2820, easing:time === 740 ? release : glide,
    transform:`translateY(${y * height + (time < 1900 ? offset : extra)}px) scale(${size}) rotate(${tilt}deg)`,
  }))
  track('.letter', 1780, 2820, path, 'linear')
  track('.letter', 905, 125, [{opacity:0}, {opacity:1}])
  track('.letter', 2540, 1, [{zIndex:2}, {zIndex:6}])
  track('.turn', 2330, 760, [{transform:'rotateX(0deg)'}, {transform:'rotateX(-180deg)'}])
  track('.upper', 3100, 1120, [{transform:'rotateX(-180deg)'}, {transform:'rotateX(0deg)'}])
  track('.lower', 3500, 1100, [{transform:'rotateX(-180deg)'}, {transform:'rotateX(0deg)'}])
  track('.middle', 3180, 860, [{filter:'brightness(.83)'}, {filter:'brightness(1)'}])
  const timer = setTimeout(() => celebrate(document.querySelector('#fireworks'), motion), 1960)
  const finish = () => tracks.forEach(track => track.finish())
  motion.addEventListener('change', finish, {once:true})
  await Promise.all(tracks.map(track => track.finished))
  clearTimeout(timer)
  motion.removeEventListener('change', finish)
  // Hand the final pose back to CSS so text rasterizes at native resolution.
  tracks.forEach(track => track.cancel())
}
