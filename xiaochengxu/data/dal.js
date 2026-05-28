const { generateId } = require('../utils/id-generator')
const { getToday, formatDate } = require('../utils/date-util')
const { initFoodLibrary, getFoodLibrary } = require('./food-library')

// ==================== 通用存储操作 ====================

function _read(key) {
  try {
    const data = wx.getStorageSync(key)
    return data ? JSON.parse(data) : null
  } catch (e) {
    return null
  }
}

function _write(key, value) {
  wx.setStorageSync(key, JSON.stringify(value))
}

// ==================== 用户 ====================

function getUser() {
  return _read('user')
}

function saveUser(user) {
  const now = new Date().toISOString()
  const existing = getUser()
  const data = {
    ...existing,
    ...user,
    updated_at: now,
    created_at: existing ? existing.created_at : now
  }
  // 确保有 id
  if (!data.id) data.id = generateId()
  // 初始化默认值
  if (data.reminder_settings === undefined) {
    data.reminder_settings = {
      breakfast: false, lunch: false, dinner: false,
      snack: false, exercise: false, weigh_in: false
    }
  }
  if (data.streak_days === undefined) data.streak_days = 0
  if (data.last_checkin_date === undefined) data.last_checkin_date = null
  _write('user', data)
  return data
}

function updateUserField(field, value) {
  const user = getUser()
  if (!user) return null
  user[field] = value
  user.updated_at = new Date().toISOString()
  _write('user', user)
  return user
}

function hasUserProfile() {
  const user = getUser()
  return !!(user && user.gender && user.height_cm && user.current_weight_kg)
}

// ==================== 体重记录 ====================

function getWeightLogs() {
  const logs = _read('weight_log') || []
  logs.sort((a, b) => a.log_date.localeCompare(b.log_date))
  return logs
}

function getWeightLogsByDate(logDate) {
  const logs = _read('weight_log') || []
  return logs.filter(l => l.log_date === logDate)
}

function addWeightLog(weightKg, logDate) {
  const logs = _read('weight_log') || []
  // 同一天已有记录则更新
  const existingIdx = logs.findIndex(l => l.log_date === logDate)
  const record = {
    id: generateId(),
    weight_kg: Math.round(weightKg * 10) / 10,
    log_date: logDate,
    created_at: new Date().toISOString()
  }
  if (existingIdx >= 0) {
    record.id = logs[existingIdx].id
    logs[existingIdx] = record
  } else {
    logs.push(record)
  }
  _write('weight_log', logs)

  // 同步更新用户当前体重
  const user = getUser()
  if (user && logDate === getToday()) {
    user.current_weight_kg = record.weight_kg
    _write('user', user)
  }
  return record
}

function deleteWeightLog(id) {
  const logs = _read('weight_log') || []
  const filtered = logs.filter(l => l.id !== id)
  _write('weight_log', filtered)
}

function getLatestWeight() {
  const logs = getWeightLogs()
  return logs.length > 0 ? logs[logs.length - 1].weight_kg : null
}

// ==================== 饮食记录 ====================

function getDietRecords(date) {
  const records = _read('diet_record') || []
  return records.filter(r => r.record_date === date)
}

function getDietRecordsByMeal(date, mealType) {
  return getDietRecords(date).filter(r => r.meal_type === mealType)
}

function addDietRecord(record) {
  const records = _read('diet_record') || []
  const newRecord = {
    id: generateId(),
    meal_type: record.meal_type,
    food_name: record.food_name,
    food_id: record.food_id || '',
    weight_g: record.weight_g,
    kcal: record.kcal,
    carb_g: record.carb_g || 0,
    protein_g: record.protein_g || 0,
    fat_g: record.fat_g || 0,
    record_date: record.record_date,
    created_at: new Date().toISOString()
  }
  records.push(newRecord)
  _write('diet_record', records)
  return newRecord
}

function deleteDietRecord(id) {
  const records = _read('diet_record') || []
  _write('diet_record', records.filter(r => r.id !== id))
}

function getDietStats(date) {
  const records = getDietRecords(date)
  return {
    totalKcal: records.reduce((sum, r) => sum + r.kcal, 0),
    carbG: Math.round(records.reduce((sum, r) => sum + r.carb_g, 0) * 10) / 10,
    proteinG: Math.round(records.reduce((sum, r) => sum + r.protein_g, 0) * 10) / 10,
    fatG: Math.round(records.reduce((sum, r) => sum + r.fat_g, 0) * 10) / 10
  }
}

// ==================== 运动记录 ====================

function getExerciseRecords(date) {
  const records = _read('exercise_record') || []
  return records.filter(r => r.record_date === date)
}

function addExerciseRecord(record) {
  const records = _read('exercise_record') || []
  const newRecord = {
    id: generateId(),
    exercise_type: record.exercise_type,
    exercise_name: record.exercise_name || record.exercise_type,
    duration_min: record.duration_min,
    estimated_kcal: record.estimated_kcal,
    record_date: record.record_date,
    created_at: new Date().toISOString()
  }
  records.push(newRecord)
  _write('exercise_record', records)
  return newRecord
}

function deleteExerciseRecord(id) {
  const records = _read('exercise_record') || []
  _write('exercise_record', records.filter(r => r.id !== id))
}

function getExerciseStats(date) {
  const records = getExerciseRecords(date)
  return {
    totalKcal: records.reduce((sum, r) => sum + r.estimated_kcal, 0),
    totalMin: records.reduce((sum, r) => sum + r.duration_min, 0)
  }
}

// ==================== 食物库 ====================

function searchFood(keyword) {
  initFoodLibrary()
  const foods = getFoodLibrary() || []
  if (!keyword || !keyword.trim()) return foods.slice(0, 30)
  const kw = keyword.trim().toLowerCase()
  return foods
    .filter(f => f.name.toLowerCase().includes(kw))
    .slice(0, 30)
}

function getFoodById(id) {
  const foods = getFoodLibrary() || []
  return foods.find(f => f.id === id) || null
}

// ==================== 每日汇总 ====================

function getDaySummary(date) {
  const dietStats = getDietStats(date)
  const exerciseStats = getExerciseStats(date)
  const user = getUser()

  const budgetKcal = user ? (user.daily_calorie_budget || 2000) : 2000
  const remainingKcal = budgetKcal - dietStats.totalKcal + exerciseStats.totalKcal

  return {
    date,
    budgetKcal,
    intakeKcal: dietStats.totalKcal,
    exerciseKcal: exerciseStats.totalKcal,
    remainingKcal,
    ringPercent: budgetKcal > 0 ? Math.round(dietStats.totalKcal / budgetKcal * 100) : 0,
    carbG: dietStats.carbG,
    proteinG: dietStats.proteinG,
    fatG: dietStats.fatG,
    targetCarbG: user ? Math.round(budgetKcal * 0.5 / 4) : 250,
    targetProteinG: user ? Math.round(budgetKcal * 0.25 / 4) : 125,
    targetFatG: user ? Math.round(budgetKcal * 0.25 / 9) : 55,
    exerciseMin: exerciseStats.totalMin
  }
}

// ==================== 打卡天数 ====================

function updateStreak() {
  const user = getUser()
  if (!user) return 0
  const today = getToday()
  const yesterday = new Date()
  yesterday.setDate(yesterday.getDate() - 1)
  const yesterdayStr = formatDate(yesterday)

  if (user.last_checkin_date === today) return user.streak_days

  if (user.last_checkin_date === yesterdayStr) {
    user.streak_days = (user.streak_days || 0) + 1
  } else {
    user.streak_days = 1
  }
  user.last_checkin_date = today
  _write('user', user)
  return user.streak_days
}

// ==================== 数据导出 ====================

function exportWeekReport() {
  const user = getUser()
  const weightLogs = getWeightLogs()
  const today = getToday()
  const weekAgo = new Date()
  weekAgo.setDate(weekAgo.getDate() - 6)
  const weekAgoStr = formatDate(weekAgo)

  const dietRecords = (_read('diet_record') || [])
    .filter(r => r.record_date >= weekAgoStr && r.record_date <= today)
  const exerciseRecords = (_read('exercise_record') || [])
    .filter(r => r.record_date >= weekAgoStr && r.record_date <= today)
  const weekWeightLogs = weightLogs.filter(l => l.log_date >= weekAgoStr)

  let report = '===== 轻减 · 周报 =====\n\n'
  report += `日期范围: ${weekAgoStr} ~ ${today}\n`
  report += `热量预算: ${user ? user.daily_calorie_budget : '--'} kcal/天\n\n`

  report += '--- 体重变化 ---\n'
  if (weekWeightLogs.length >= 2) {
    const first = weekWeightLogs[0].weight_kg
    const last = weekWeightLogs[weekWeightLogs.length - 1].weight_kg
    const change = (last - first).toFixed(1)
    report += `起始: ${first}kg  →  最新: ${last}kg  (${change > 0 ? '+' : ''}${change}kg)\n`
  } else {
    report += '数据不足\n'
  }

  const totalIntake = dietRecords.reduce((s, r) => s + r.kcal, 0)
  const totalExercise = exerciseRecords.reduce((s, r) => s + r.estimated_kcal, 0)
  report += `\n--- 热量统计 ---\n`
  report += `7天摄入: ${totalIntake} kcal\n`
  report += `7天运动消耗: ${totalExercise} kcal\n`

  return report
}

module.exports = {
  getUser,
  saveUser,
  updateUserField,
  hasUserProfile,
  getWeightLogs,
  getWeightLogsByDate,
  addWeightLog,
  deleteWeightLog,
  getLatestWeight,
  getDietRecords,
  getDietRecordsByMeal,
  addDietRecord,
  deleteDietRecord,
  getDietStats,
  getExerciseRecords,
  addExerciseRecord,
  deleteExerciseRecord,
  getExerciseStats,
  searchFood,
  getFoodById,
  getDaySummary,
  updateStreak,
  exportWeekReport
}
