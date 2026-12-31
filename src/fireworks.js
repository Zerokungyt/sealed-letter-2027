// Shell trails use an analytic drag curve so slow frames still finish on time.
const palette = ['#ebc483', '#fff9e7', '#ffe6ac', '#cfa56b']
const sequence = [
  [.06,.19,.26,0], [.38,.81,.32,1], [.88,.64,.16,2], [1.18,.32,.37,3],
  [1.75,.91,.21,0], [2.17,.1,.42,2], [2.5,.73,.47,0], [3.02,.24,.17,1],
  [3.57,.85,.35,2], [4.21,.13,.24,3], [4.5,.7,.2,1], [4.77,.35,.21,0],
  [5.18,.89,.39,0], [5.35,.16,.37,1],
]
export function celebrate(canvas, motion) {
  if (motion.reduced) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  canvas.hidden = false
  const mobile = canvas.clientWidth < 700
  const dpr = Math.min(devicePixelRatio, mobile ? 1.5 : 1.3)
  let w, h, scale
  function resize() {
    w = canvas.clientWidth
    h = canvas.clientHeight
    scale = Math.min(h, w * .96)
    canvas.width = Math.round(w * dpr)
    canvas.height = Math.round(h * dpr)
    ctx.scale(dpr, dpr)
    ctx.lineCap = 'round'
  }
  const observer = new ResizeObserver(resize)
  observer.observe(canvas)
  resize()
  const shells = sequence.map(([delay, x, y, color], i) => {
    const count = mobile ? 68 : 124
    const size = (.73 + Math.random() * .45) * .22
    const points = Array.from({length: count}, (_, j) => {
      const angle = Math.PI * 2 * (j+Math.random()*.5)/count
      const speed = (j%3 ? .73 + Math.random()*.35 : .29 + Math.random()*.42) * size
      return {
        vx: Math.cos(angle)*speed, vy: Math.sin(angle)*speed,
        life: 1.18 + Math.random()*.93,
        color: palette[j%11 ? color : 1], seed: Math.random()*123,
      }
    })
    return { start: delay, x, y, points, drift: (i%2 ? -.04 : .04) }
  })
  let start
  function tick(timestamp) {
    start ??= timestamp
    const elapsed = (timestamp-start)/1000
    if (elapsed > 8.2 || motion.reduced) {
      observer.disconnect()
      canvas.hidden = true
      canvas.width = canvas.height = 1
      return
    }
    ctx.clearRect(0,0,w,h)
    for (const shell of shells) {
      const age = elapsed - shell.start
      if (age < 0 || age > 2.75) continue
      const portrait = w < .92*h
      const x = w * shell.x, y = h * (portrait ? .04 + shell.y*.29 : shell.y)
      const time = age - .58
      if (time < 0) {
        ctx.fillStyle = palette[0]
        for (let j=0; j<42; j++) {
          const progress = -time/.58 + j*.007
          ctx.globalAlpha = (1-j/42)**2 * (portrait && progress > .55 ? .38 : 1)
          ctx.fillRect(x+shell.drift*w*progress+Math.random(), y+(h*.88-y)*progress**1.64, 1.5, 2.6)
        }
        continue
      }
      const distance = t => scale * (1-Math.exp(-2.1*t))
      const gravity = t => .044 * scale * t*t
      for (const p of shell.points) {
        if (time >= p.life) continue
        const fade = 1-time/p.life
        ctx.strokeStyle = p.color
        ctx.beginPath()
        const tail = Math.max(0, time-.14)
        const px = t => x+p.vx*distance(t)
        const py = t => y+p.vy*distance(t)+gravity(t)
        const endX = px(time), endY = py(time)
        // Let the gold rain die away as it reaches the letter.
        const dim = endY > h*.37 && Math.abs(endX-w*.5) < (portrait ? w*.38 : w*.16) ? .22 : 1
        ctx.moveTo(px(tail),py(tail))
        ctx.lineTo(endX,endY)
        ctx.globalAlpha = dim*fade*.76
        ctx.lineWidth = mobile ? .7 : 1.02
        ctx.stroke()
        ctx.fillStyle = p.color
        for (let j=0;j<6;j++) {
          const t = Math.max(0,time-.042*j)
          const size = (mobile ? 1.7 : 2.3)*(1-j*.12)
          ctx.globalAlpha = dim * (1-j/6) * Math.sqrt(fade) * (.84+.16*Math.cos(p.seed+time*21+j))
          ctx.fillRect(px(t),py(t),size,size)
        }
      }
    }
    requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
