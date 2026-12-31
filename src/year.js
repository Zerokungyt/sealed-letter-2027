import { outlines } from './outlines.js'

// Reuse the original sculpture's contours as stacked, beveled paper dies.
function numeral(digit) {
  const path = outlines[digit].join(' ')
  return `<svg viewBox="-4 -4 76 114" aria-hidden="true" fill-rule="evenodd">
    <path d="${path}" fill="#67452c" transform="translate(2 4)"/>
    <path d="${path}" fill="#b18a54" transform="translate(1.5 3)"/>
    <path d="${path}" fill="#8b693f" transform="translate(1 1.7)"/>
    <path d="${path}" fill="#fff3ce" stroke="#fff4d7" stroke-width=".8" transform="translate(-.55 -.65)"/>
    <path d="${path}" fill="currentColor" stroke="#c69f65" stroke-width=".4"/>
  </svg>`
}

export function year(turn = false) {
  const last = turn
    ? `<span class="turn">${numeral(6)}${numeral(7)}</span>`
    : numeral(7)
  return `<span class="numerals" aria-hidden="true">${numeral(2)}${numeral(0)}${numeral(2)}${last}</span>`
}
