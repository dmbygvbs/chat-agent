const { getUser, saveUser, hasUserProfile, exportWeekReport, getWeightLogs } = require('../../data/dal')
const { calcBMR, calcTDEE, calcDailyBudget } = require('../../utils/nutrition')
const { ACTIVITY_LABELS, VALIDATION } = require('../../data/constants')
const { getToday } = require('../../utils/date-util')

Component({
  data: {
    userProfile: null,
    hasSetup: false,
    showSetupForm: false,
    showDisclaimer: false,

    setupForm: {
      gender: 'male',
      age: '',
      heightCm: '',
      currentWeightKg: '',
      targetWeightKg: '',
      activityLevel: 'sedentary'
    },

    activityOptions: [
      { key: 'sedentary', label: '久坐不动' },
      { key: 'light', label: '轻度活动' },
      { key: 'moderate', label: '中度活动' },
      { key: 'active', label: '高度活跃' }
    ],

    calculated: { bmr: 0, tdee: 0, budget: 0 },

    // 提醒设置
    reminders: {
      breakfast: false, lunch: false, dinner: false,
      snack: false, exercise: false, weigh_in: false
    },

    exportResult: '',
    showExport: false
  },

  lifetimes: {
    attached() {
      this._loadUser()
    }
  },

  pageLifetimes: {
    show() {
      this._loadUser()
    }
  },

  methods: {
    _loadUser() {
      const user = getUser()
      const hasSetup = hasUserProfile()

      const data = {
        userProfile: user,
        hasSetup,
        showDisclaimer: !wx.getStorageSync('disclaimer_accepted')
      }

      if (user) {
        data.setupForm = {
          gender: user.gender || 'male',
          age: user.age ? String(user.age) : '',
          heightCm: user.height_cm ? String(user.height_cm) : '',
          currentWeightKg: user.current_weight_kg ? String(user.current_weight_kg) : '',
          targetWeightKg: user.target_weight_kg ? String(user.target_weight_kg) : '',
          activityLevel: user.activity_level || 'sedentary'
        }
        if (user.daily_calorie_budget) {
          data.calculated = {
            bmr: user.bmr || 0,
            tdee: user.tdee || 0,
            budget: user.daily_calorie_budget
          }
        }
        if (user.reminder_settings) {
          data.reminders = { ...user.reminder_settings }
        }
      }

      this.setData(data)
    },

    // 表单变更
    onGenderChange(e) {
      this.setData({ 'setupForm.gender': e.currentTarget.dataset.gender })
    },

    onAgeInput(e) {
      this.setData({ 'setupForm.age': e.detail.value })
    },

    onHeightInput(e) {
      this.setData({ 'setupForm.heightCm': e.detail.value })
    },

    onCurrentWeightInput(e) {
      this.setData({ 'setupForm.currentWeightKg': e.detail.value })
    },

    onTargetWeightInput(e) {
      this.setData({ 'setupForm.targetWeightKg': e.detail.value })
    },

    onActivityChange(e) {
      this.setData({ 'setupForm.activityLevel': e.currentTarget.dataset.level })
    },

    // 计算并保存
    onCalculate() {
      const f = this.data.setupForm
      const age = parseInt(f.age)
      const height = parseFloat(f.heightCm)
      const currentWeight = parseFloat(f.currentWeightKg)
      const targetWeight = parseFloat(f.targetWeightKg)

      // 校验
      if (!age || age < VALIDATION.age.min || age > VALIDATION.age.max) {
        wx.showToast({ title: `请输入合理的年龄(${VALIDATION.age.min}-${VALIDATION.age.max})`, icon: 'none' })
        return
      }
      if (!height || height < VALIDATION.height.min || height > VALIDATION.height.max) {
        wx.showToast({ title: `请输入合理的身高(${VALIDATION.height.min}-${VALIDATION.height.max}cm)`, icon: 'none' })
        return
      }
      if (!currentWeight || currentWeight < VALIDATION.weight.min || currentWeight > VALIDATION.weight.max) {
        wx.showToast({ title: `请输入合理的体重(${VALIDATION.weight.min}-${VALIDATION.weight.max}kg)`, icon: 'none' })
        return
      }
      if (!targetWeight || targetWeight < VALIDATION.weight.min || targetWeight > VALIDATION.weight.max) {
        wx.showToast({ title: `请输入合理的目标体重(${VALIDATION.weight.min}-${VALIDATION.weight.max}kg)`, icon: 'none' })
        return
      }

      const bmr = Math.round(calcBMR(f.gender, currentWeight, height, age))
      const tdee = calcTDEE(bmr, f.activityLevel)
      const { budget, isSafetyLimited } = calcDailyBudget(tdee, f.gender)

      this.setData({
        calculated: { bmr, tdee, budget }
      })

      if (isSafetyLimited) {
        wx.showToast({ title: `热量预算已设为安全下限 ${budget} kcal`, icon: 'none', duration: 2000 })
      }

      saveUser({
        gender: f.gender,
        age,
        height_cm: height,
        current_weight_kg: currentWeight,
        target_weight_kg: targetWeight,
        activity_level: f.activityLevel,
        daily_calorie_budget: budget,
        bmr,
        tdee
      })

      this._loadUser()
      wx.showToast({ title: '保存成功', icon: 'success' })
    },

    // 提醒开关
    onReminderChange(e) {
      const { key } = e.currentTarget.dataset
      const reminders = { ...this.data.reminders }
      reminders[key] = !reminders[key]
      this.setData({ reminders })
      saveUser({ reminder_settings: reminders })
    },

    // 订阅消息
    onRequestReminder() {
      wx.requestSubscribeMessage({
        tmplIds: [], // 需要到微信公众平台配置模板ID
        success: () => {
          wx.showToast({ title: '订阅成功', icon: 'success' })
        },
        fail: () => {
          wx.showToast({ title: '订阅失败或已拒绝', icon: 'none' })
        }
      })
    },

    // 数据导出
    onExport() {
      const report = exportWeekReport()
      this.setData({ exportResult: report, showExport: true })
    },

    onCloseExport() {
      this.setData({ showExport: false })
    },

    onCopyExport() {
      wx.setClipboardData({
        data: this.data.exportResult,
        success: () => wx.showToast({ title: '已复制', icon: 'success' })
      })
    },

    // 免责声明
    onAcceptDisclaimer() {
      wx.setStorageSync('disclaimer_accepted', true)
      this.setData({ showDisclaimer: false })
    },

    // 跳转体重详情
    onGoWeightDetail() {
      wx.navigateTo({ url: '/pages/weight-detail/weight-detail' })
    }
  }
})
