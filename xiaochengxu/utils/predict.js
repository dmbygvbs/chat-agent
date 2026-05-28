const { KCAL_PER_KG_FAT, MIN_DAYS_FOR_PREDICTION } = require('../data/constants')
const { getToday, diffDays, addDays } = require('./date-util')

/**
 * 基于累计热量缺口预测达标日期
 * 需 ≥7 天数据才开始预测
 */
function predictTargetDate(weightLogs, dietRecords, exerciseRecords, user) {
  if (!user || !weightLogs.length) return null

  const currentWeight = weightLogs[weightLogs.length - 1].weight_kg
  const targetWeight = user.target_weight_kg
  const weightToLose = currentWeight - targetWeight

  // 已经达标
  if (weightToLose <= 0) {
    return {
      predictedDate: null,
      avgDailyDeficit: 0,
      totalDeficit: 0,
      daysRemaining: 0,
      progressPercent: 100,
      isAchieved: true,
      insufficientData: false
    }
  }

  // 汇总所有日期的净热量缺口
  const dailyDeficit = {}
  const today = getToday()

  dietRecords.forEach(r => {
    if (!dailyDeficit[r.record_date]) dailyDeficit[r.record_date] = 0
    dailyDeficit[r.record_date] += r.kcal
  })

  exerciseRecords.forEach(r => {
    if (!dailyDeficit[r.record_date]) dailyDeficit[r.record_date] = 0
    dailyDeficit[r.record_date] -= r.estimated_kcal
  })

  const days = Object.keys(dailyDeficit)
  if (days.length < MIN_DAYS_FOR_PREDICTION) {
    // 计算当前进度百分比
    const totalLost = (weightLogs[0].weight_kg || currentWeight) - currentWeight
    const totalToLose = (weightLogs[0].weight_kg || currentWeight) - targetWeight
    const progressPercent = totalToLose > 0 ? Math.min(Math.round(totalLost / totalToLose * 100), 100) : 0

    return {
      predictedDate: null,
      avgDailyDeficit: 0,
      totalDeficit: 0,
      daysRemaining: 0,
      progressPercent: Math.max(progressPercent, 0),
      isAchieved: false,
      insufficientData: true
    }
  }

  // 累计净缺口（饮食摄入 - 运动消耗，与预算比较）
  let totalNetDeficit = 0
  days.forEach(date => {
    totalNetDeficit += (user.daily_calorie_budget || 0) - dailyDeficit[date]
  })

  const avgDailyDeficit = totalNetDeficit / days.length
  const deficitNeeded = weightToLose * KCAL_PER_KG_FAT
  const daysRemaining = avgDailyDeficit > 0 ? Math.ceil(deficitNeeded / avgDailyDeficit) : 9999
  const predictedDate = avgDailyDeficit > 0 ? addDays(today, daysRemaining) : null

  const totalLost = (weightLogs[0].weight_kg || currentWeight) - currentWeight
  const totalToLose = (weightLogs[0].weight_kg || currentWeight) - targetWeight
  const progressPercent = totalToLose > 0 ? Math.min(Math.round(totalLost / totalToLose * 100), 100) : 0

  return {
    predictedDate,
    avgDailyDeficit: Math.round(avgDailyDeficit),
    totalDeficit: Math.round(totalNetDeficit),
    daysRemaining,
    progressPercent: Math.max(progressPercent, 0),
    isAchieved: false,
    insufficientData: false
  }
}

module.exports = { predictTargetDate }
