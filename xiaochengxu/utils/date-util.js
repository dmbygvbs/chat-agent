function formatDate(date) {
  const d = date instanceof Date ? date : new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function formatDisplayDate(dateStr) {
  const d = new Date(dateStr)
  return `${d.getMonth() + 1}月${d.getDate()}日`
}

function getWeekDay(dateStr) {
  const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  const d = new Date(dateStr)
  return days[d.getDay()]
}

function getToday() {
  return formatDate(new Date())
}

function getYesterday() {
  const d = new Date()
  d.setDate(d.getDate() - 1)
  return formatDate(d)
}

function getDateRange(daysBack) {
  const to = new Date()
  const from = new Date()
  from.setDate(from.getDate() - daysBack + 1)
  return { from: formatDate(from), to: formatDate(to) }
}

function addDays(dateStr, n) {
  const d = new Date(dateStr)
  d.setDate(d.getDate() + n)
  return formatDate(d)
}

function diffDays(dateStr1, dateStr2) {
  const d1 = new Date(dateStr1)
  const d2 = new Date(dateStr2)
  return Math.round((d2 - d1) / (1000 * 60 * 60 * 24))
}

function getDatesInRange(fromDate, toDate) {
  const dates = []
  let current = new Date(fromDate)
  const end = new Date(toDate)
  while (current <= end) {
    dates.push(formatDate(current))
    current.setDate(current.getDate() + 1)
  }
  return dates
}

module.exports = {
  formatDate,
  formatDisplayDate,
  getWeekDay,
  getToday,
  getYesterday,
  getDateRange,
  addDays,
  diffDays,
  getDatesInRange
}
