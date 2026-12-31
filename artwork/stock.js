// Offline press. The browser supplies SVG rasterization and the WebP encoder.
const { abs, hypot, sin, cos, atan2, exp, max, min, sqrt } = Math
let seed = 2027
function random() {
  seed = Math.imul(1664525, seed) + 1013904223 >>> 0
  return seed / 4294967296
}
function surface(size) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  return canvas.getContext('2d', {willReadFrequently:true})
}

function paper() {
  const size = 640
  const ctx = surface(size)
  const stock = ctx.createImageData(size, size)
  const relief = new Float32Array(size * size)
  // Pulp at different scales, lit across the grain.
  for (const step of [1, 2, 4, 8, 16, 32, 64]) {
    const n = size/step
    const grid = Float32Array.from({length:n*n}, () => random()-.5)
    const val = (x,y) => grid[(x%n)+(y%n)*n]
    for (let i=0; i<relief.length; i++) {
      const x = i%size / step, y = Math.floor(i/size)/step
      const a = Math.floor(x), b = Math.floor(y), s = x-a, t = y-b
      relief[i] += ((1-s)*((1-t)*val(a,b)+t*val(a,b+1)) + s*((1-t)*val(a+1,b)+t*val(a+1,b+1))) * (step**.42)
    }
  }
  for (let i=0; i<relief.length; i++) {
    const value = 225 + 26*(relief[i]-relief[(i+size+1)%relief.length]) + (random()-.5)*23
    stock.data.set([value, value, value, 255], 4*i)
  }
  ctx.putImageData(stock,0,0)
  for (let i=0;i<4900;i++) {
    const x=random()*size, y=random()*size, r=1+random()**3*22, a=random()*6.28
    ctx.lineWidth=.3+random()*1.5
    ctx.strokeStyle=random()<.57?'#fff9':'#6a42171c'
    ctx.beginPath()
    ctx.moveTo(x,y)
    ctx.quadraticCurveTo(x+r*.8*cos(a+.4), y+r*.8*sin(a+.4), x+r*cos(a),y+r*sin(a))
    ctx.stroke()
  }
  return ctx.canvas.toDataURL('image/webp', .91)
}

async function wax(svg) {
  const size=768, ctx=surface(size)
  const image=new Image()
  image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)
  await image.decode()
  function stamp(radius) {
    ctx.filter='blur('+radius+'px)'
    ctx.drawImage(image,0,0)
    ctx.filter='none'
    return ctx.getImageData(0,0,size,size).data
  }
  const fine=stamp(1.6), soft=stamp(4)
  const heights=new Float32Array(size*size)
  const pixels=ctx.createImageData(size,size)
  const bell=x=>exp(-x*x)
  // Model the squeezed-out lip, the press rim and its two engraved circles.
  for(let i=0;i<heights.length;i++) {
    const x=(i%size-size/2)/3, y=(Math.floor(i/size)-size/2)/3
    const a=atan2(y,x), r=hypot(x,y)
    const wobble=sin(a*3+2)*4+cos(a*5+.2)*2.8+sin(a*7)*2.2+sin(a*12+1)+cos(a*20)*.6
    const outer=115+wobble-2*sin(a)-1.6*cos(a)
    const edge=outer-r
    if(edge<=0) continue
    const ring=r+.32*sin(12*a)+.21*cos(6*a)+.4*sin(3*a)
    const lip=(ring-94)/(outer-94)
    let h=6+1.5*cos(x*.05)*sin(y*.037)
    if(lip>0) {
      const crown=max(0,1-((lip-.45)/.56)**2)
      h+=crown**.65*(9+sin(a*6)+wobble*.34+cos(a*8)*.55)
      h+=.65*sin(20*a+lip*3)*crown
    }
    h-=2.5*bell((ring-94)/2)
    h+=3.5*bell((ring-90.5)/1.8)+1.6*bell((ring-84)/1.2)
    h+=((fine[4*i]*.45+soft[4*i]*.55)/255)*4
    h+=.06*sin(x*.4+y*.1)*cos(.32*y)+.012*sin(r*1.35)+.055*(random()-.5)
    heights[i]=h*sqrt(min(1,edge/3))
  }
  const at=(i,dx,dy)=>heights[i+dx+dy*size]
  for(let i=0;i<heights.length;i++) {
    const h=heights[i]
    if(!h) continue
    const x=(at(i,-2,0)-at(i,2,0))*.75, y=(at(i,0,-2)-at(i,0,2))*.75
    const len=hypot(x,y,1)
    const light=max(0,(-.48*x-.7*y+.53)/len)
    const glint=max(0,(-.31*x-.43*y+.847)/len)
    const bounce=max(0,(.67*x+.71*y+.21)/len)
    let shadow=0, occlusion=0
    for(const k of [4,9,16,26,42]) {
      shadow=max(shadow, (at(i,-Math.round(k*.68),-k)-h)/k)
      occlusion+=max(0,(at(i,k,0)+at(i,-k,0)+at(i,0,k)+at(i,0,-k)-4*h)/k)
    }
    const ao=exp(-.24*occlusion-.98*max(0,shadow-.16))
    const sheen=(21*glint**8+86*glint**48+62*glint**150+36*bounce**16)*ao
    const redness=(45+126*light+25*bounce**3)*ao
    const grain=(random()-.5)*7
    pixels.data.set([30+redness+sheen+grain,3+.066*redness+sheen*.84+grain,9+.095*redness+sheen*.74+grain,255],i*4)
  }
  ctx.putImageData(pixels,0,0)
  const final=surface(480)
  final.imageSmoothingQuality='high'
  final.drawImage(ctx.canvas,0,0,480,480)
  return final.canvas.toDataURL('image/webp',.97)
}
