const { getUser, getWeightLogs, addWeightLog, deleteWeightLog, getDietRecords, getExerciseRecords, updateStreak } = require('../../data/dal')
const { getToday, formatDate, formatDisplayDate, addDays } = require('../../utils/date-util')
const { predictTargetDate } = require('../../utils/predict')
const { VALIDATION } = require('../../data/constants')

Component({
  data: {
    weightLogs: [],

    // 图表数据
    chartLabels: [],
    chartValues: [],
    targetLine: 0,
    predictionLabels: [],
    predictionValues: [],

    // 统计
    currentWeight: 0,
    targetWeight: 0,
    initialWeight: 0,
    totalLost: 0,
    remaining: 0,
    progressPercent: 0,
    predictedDate: null,
    predictionInsufficient: true,

    // 录入
    inputWeight: '',
    inputDate: getToday(),

    showDisclaimer: false
  },

  lifetimes: {
    attached() {
      this._loadData()
    }
  },

  methods: {
    _loadData() {
      const user = getUser()
      const weightLogs = getWeightLogs()
      const dietRecords = _readAll('diet_record')
      const exerciseRecords = _readAll('exercise_record')

      // 图表数据
      const chartLabels = weightLogs.map(l => formatDisplayDate(l.log_date))
      const chartValues = weightLogs.map(l => l.weight_kg)

      // 预测
      const prediction = predictTargetDate(weightLogs, dietRecords, exerciseRecords, user)

      // 预测数据（未来7个点）
      const predictionLabels = []
      const predictionValues = []
      if (prediction && !prediction.insufficientData && prediction.predictedDate && weightLogs.length > 0) {
        const lastWeight = weightLogs[weightLogs.length - 1].weight_kg
        const targetWeight = user.target_weight_kg
        const today = getToday()
        const predDays = prediction.daysRemaining
        const step = predDays > 0 ? (lastWeight - targetWeight) / predDays : 0

        for (let i = 1; i <= Math.min(predDays, 14); i += Math.max(1, Math.floor(predDays / 7))) {
          if (i > predDays) break
          const date = addDays(today, i)
          predictionLabels.push(formatDisplayDate(date))
          predictionValues.push(Math.round((lastWeight - step * i) * 10) / 10)
        }
        // 确保最后一个点是目标体重
        if (predictionLabels.length > 0) {
          predictionValues[predictionValues.length - 1] = targetWeight
        }
      }

      const currentWeight = weightLogs.length > 0 ? weightLogs[weightLogs.length - 1].weight_kg : (user ? user.current_weight_kg : 0)
      const targetWeight = user ? user.target_weight_kg : 0
      const initialWeight = weightLogs.length > 0 ? weightLogs[0].weight_kg : currentWeight
      const totalLost = initialWeight - currentWeight
      const remaining = currentWeight - targetWeight
      const totalToLose = initialWeight - targetWeight
      const progressPercent = totalToLose > 0 ? Math.round((initialWeight - currentWeight) / totalToLose * 100) : (remaining <= 0 ? 100 : 0)

      this.setData({
        weightLogs,
        chartLabels,
        chartValues,
        targetLine: targetWeight,
        predictionLabels,
        predictionValues,
        currentWeight,
        targetWeight,
        initialWeight,
        totalLost: Math.round(totalLost * 10) / 10,
        remaining: Math.round(Math.max(remaining, 0) * 10) / 10,
        progressPercent: Math.min(Math.max(progressPercent, 0), 100),
        predictedDate: prediction ? prediction.predictedDate : null,
        predictionInsufficient: prediction ? prediction.insufficientData : true,
        inputDate: getToday()
      })
    },

    onWeightInput(e) {
      this.setData({ inputWeight: e.detail.value })
    },

    onDateChange(e) {
      this.setData({ inputDate: e.detail.value })
    },

    onRecordWeight() {
      const weight = parseFloat(this.data.inputWeight)
      const date = this.data.inputDate

      if (!weight || weight < VALIDATION.weight.min || weight > VALIDATION.weight.max) {
        wx.showToast({ title: `请输入合理体重(${VALIDATION.weight.min}-${VALIDATION.weight.max}kg)`, icon: 'none' })
        return
      }
      if (!date) {
        wx.showToast({ title: '请选择日期', icon: 'none' })
        return
      }

      addWeightLog(weight, date)
      updateStreak()
      this.setData({ inputWeight: '' })
      this._loadData()
      wx.showToast({ title: '已记录', icon: 'success' })
    },

    onDeleteWeight(e) {
      const { id } = e.currentTarget.dataset
      wx.showModal({
        title: '确认删除',
        content: '删除此体重记录？',
        success: (res) => {
          if (res.confirm) {
            deleteWeightLog(id)
            this._loadData()
          }
        }
      })
    }
  }
})

// 辅助：读取所有记录
function _readAll(key) {
  try {
    const data = wx.getStorageSync(key)
    return data ? JSON.parse(data) : []
  } catch (e) {
    return []
  }
}
