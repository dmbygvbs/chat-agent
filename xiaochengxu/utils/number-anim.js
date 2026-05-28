/**
 * 数字滚动动画（ease-out cubic）
 * @param {function} onFrame - 每帧回调 (currentValue) => void
 * @param {number} durationMs - 动画时长
 * @returns {function} stop - 停止动画
 */
function animateNumber(from, to, durationMs, onFrame) {
  if (from === to) {
    onFrame(to)
    return () => {}
  }

  const startTime = Date.now()
  let stopped = false

  function step() {
    if (stopped) return

    const elapsed = Date.now() - startTime
    const progress = Math.min(elapsed / durationMs, 1)
    // ease-out cubic
    const eased = 1 - Math.pow(1 - progress, 3)
    const current = from + (to - from) * eased

    if (to % 1 === 0) {
      onFrame(Math.round(current))
    } else {
      onFrame(Math.round(current * 10) / 10)
    }

    if (progress < 1) {
      // 使用 setTimeout 代替 requestAnimationFrame（小程序兼容性更好）
      setTimeout(step, 16)
    } else {
      onFrame(to)
    }
  }

  setTimeout(step, 16)

  return () => { stopped = true }
}

module.exports = { animateNumber }
