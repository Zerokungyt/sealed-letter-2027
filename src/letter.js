import cats from './cats.webp'
import roses from './roses.svg'
import { year } from './year.js'

// Called only after the press passes the time gate. Ink is real, selectable text.
export function makeLetter() {
  const letter = document.createElement('article')
  letter.className = 'letter'
  letter.inert = true
  letter.setAttribute('aria-labelledby', 'title')
  letter.innerHTML = `
    <div class="fold upper">
      <div class="face recto">
        <h2 lang="en" id="title" tabindex="-1">Happy New Year 2027</h2>
        <p>ขอให้ปี 2027 เป็นปีที่ใจดีกับเธอ<br>
          มีเรื่องราวดี ๆ ให้ได้จดจำ<br>
          มีรอยยิ้มมากกว่าน้ำตา</p>
      </div>
      <div class="face verso" aria-hidden="true">${year(true)}</div>
    </div>
    <div class="face middle">
      <p>ขอให้ทุกความตั้งใจค่อย ๆ ผลิบาน<br>
        และทุกความฝันเข้าใกล้ความจริงขึ้นอีกนิด</p>
      <p>แม้บางวันจะเหนื่อยล้า<br>
        ก็ขอให้เธอมีพื้นที่ให้พักใจ<br>
        และมีความสุขกับสิ่งเล็ก ๆ รอบตัวเสมอ</p>
    </div>
    <div class="fold lower">
      <div class="face recto">
        <p>สุขสันต์วันปีใหม่นะ ♡</p>
        <img class="bouquet" src="${roses}" width="200" height="220" alt=""
          style="position:absolute; width:20cqw; height:auto; left:2.5cqw; top:17.8cqw; mix-blend-mode:multiply">
        <img class="cats" src="${cats}" width="768" height="512" alt="แมวเปอร์เซียขนฟูสีดำกับแมววิเชียรมาศสีครีมตาสีฟ้านั่งอิงกัน มีช่อกุหลาบแดงอยู่ทั้งสองข้าง">
        <img class="bouquet" src="${roses}" width="200" height="220" alt=""
          style="position:absolute; width:20cqw; height:auto; left:65cqw; top:11.6cqw; transform:scaleX(-1); mix-blend-mode:multiply">
        <span class="signature" lang="en">by Lukinn</span>
      </div>
      <div class="face verso" aria-hidden="true"></div>
    </div>`
  return letter
}
