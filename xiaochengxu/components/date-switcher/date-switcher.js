const { formatDisplayDate, getWeekDay, getToday, addDays } = require('../../utils/date-util')

Component({
  properties: {
    date: {
      type: String,
      value: getToday()
    }
  },
  data: {
    displayDate: '',
    weekDay: '',
    isToday: true
  },
  observers: {
    'date': function(dateStr) {
      this.setData({
        displayDate: formatDisplayDate(dateStr),
        weekDay: getWeekDay(dateStr),
        isToday: dateStr === getToday()
      })
    }
  },
  lifetimes: {
    attached() {
      const d = this.data.date || getToday()
      this.setData({
        displayDate: formatDisplayDate(d),
        weekDay: getWeekDay(d),
        isToday: d === getToday()
      })
    }
  },
  methods: {
    onPrev() {
      const prev = addDays(this.data.date, -1)
      this.triggerEvent('change', { date: prev, direction: 'prev' })
    },
    onNext() {
      const next = addDays(this.data.date, 1)
      // 不允许超过今天
      if (next > getToday()) return
      this.triggerEvent('change', { date: next, direction: 'next' })
    },
    onToday() {
      const today = getToday()
      if (today !== this.data.date) {
        this.triggerEvent('change', { date: today, direction: 'today' })
      }
    }
  }
})
