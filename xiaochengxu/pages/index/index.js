const { getUser, hasUserProfile, getDaySummary, getWeightLogs, getLatestWeight, updateStreak } = require('../../data/dal')
const { getToday, getWeekDay, formatDisplayDate, getDateRange } = require('../../utils/date-util')
const { estimateStepCalories } = require('../../utils/nutrition')

Component({
  data: {
    loading: true,
    hasSetup: false,
    todayDate: '',
    todayWeekDay: '',
    displayDate: '',
    streakDays: 0,

    // 热量环
    budgetKcal: 2000,
    intakeKcal: 0,
    exerciseKcal: 0,
    remainingKcal: 0,
    ringPercent: 0,

    // 步数 & 运动
    todaySteps: 0,
    stepCalories: 0,

    // 体重
    currentWeight: null,
    targetWeight: null,
    weightTrendLabels: [],
    weightTrendValues: [],

    // 浮动按钮
    fabExpanded: false
  },

  lifetimes: {
    attached() {
      this._loadAll()
    }
  },

  pageLifetimes: {
    show() {
      this._loadAll()
    }
  },

  methods: {
    _loadAll() {
      const today = getToday()
      const user = getUser()
      const hasSetup = hasUserProfile()
      const summary = getDaySummary(today)
      const weightLogs = getWeightLogs()

      // 体重趋势（最近7天）
      const range = getDateRange(7)
      const recentLogs = weightLogs.filter(l => l.log_date >= range.from && l.log_date <= range.to)
      const trendLabels = []
      const trendValues = []
      if (recentLogs.length > 0) {
        recentLogs.forEach(l => {
          trendLabels.push(formatDisplayDate(l.log_date))
          trendValues.push(l.weight_kg)
        })
      }

      // 步数（从本地存储读取）
      const stepsData = wx.getStorageSync('today_steps')
      const todaySteps = (stepsData && stepsData.date === today) ? stepsData.steps : 0

      const streakDays = user ? (user.streak_days || 0) : 0

      this.setData({
        loading: false,
        hasSetup,
        todayDate: today,
        todayWeekDay: getWeekDay(today),
        displayDate: formatDisplayDate(today),
        streakDays,
        budgetKcal: summary.budgetKcal,
        intakeKcal: summary.intakeKcal,
        exerciseKcal: summary.exerciseKcal,
        remainingKcal: summary.remainingKcal,
        ringPercent: summary.ringPercent,
        todaySteps,
        stepCalories: estimateStepCalories(todaySteps),
        currentWeight: user ? user.current_weight_kg : getLatestWeight(),
        targetWeight: user ? user.target_weight_kg : null,
        weightTrendLabels: trendLabels,
        weightTrendValues: trendValues
      })
    },

    onTapCalorieRing() {
      wx.navigateTo({ url: '/pages/record/record?tab=diet' })
    },

    onTapSteps() {
      wx.navigateTo({ url: '/pages/record/record?tab=exercise' })
    },

    onTapExerciseCard() {
      wx.navigateTo({ url: '/pages/record/record?tab=exercise' })
    },

    onTapWeight() {
      wx.navigateTo({ url: '/pages/weight-detail/weight-detail' })
    },

    onFabToggle(e) {
      this.setData({ fabExpanded: e.detail.expanded })
    },

    onFabSelect(e) {
      const { action } = e.detail
      const tab = action === 'diet' ? 'diet' : 'exercise'
      wx.navigateTo({ url: `/pages/record/record?tab=${tab}` })
    },

    onGoSetup() {
      wx.navigateTo({ url: '/pages/profile/profile' })
    }
  }
})
