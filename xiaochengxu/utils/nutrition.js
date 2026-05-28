const {
  ACTIVITY_MULTIPLIERS,
  MET_VALUES,
  MACRO_RATIOS,
  MACRO_KCAL_PER_GRAM,
  KCAL_PER_KG_FAT,
  STEP_CALORIE_COEFFICIENT,
  STEP_BASELINE,
  CALORIE_DEFICIT,
  MIN_BUDGET_MALE,
  MIN_BUDGET_FEMALE
} = require('../data/constants')

/**
 * Mifflin-St Jeor BMR 计算
 */
function calcBMR(gender, weightKg, heightCm, age) {
  const w = 10 * weightKg
  const h = 6.25 * heightCm
  const a = 5 * age
  if (gender === 'male') {
    return w + h - a + 5
  }
  return w + h - a - 161
}

/**
 * TDEE = BMR × 活动系数
 */
function calcTDEE(bmr, activityLevel) {
  const multiplier = ACTIVITY_MULTIPLIERS[activityLevel] || 1.2
  return Math.round(bmr * multiplier)
}

/**
 * 每日摄入预算 = TDEE - 500，不低于安全下限
 */
function calcDailyBudget(tdee, gender) {
  const raw = tdee - CALORIE_DEFICIT
  const minBudget = gender === 'male' ? MIN_BUDGET_MALE : MIN_BUDGET_FEMALE
  const budget = Math.max(raw, minBudget)
  return {
    budget: Math.round(budget),
    deficit: CALORIE_DEFICIT,
    isSafetyLimited: raw < minBudget
  }
}

/**
 * 营养素目标克数
 */
function calcMacroTargets(dailyBudget) {
  return {
    carbG: Math.round(dailyBudget * MACRO_RATIOS.carb / MACRO_KCAL_PER_GRAM.carb),
    proteinG: Math.round(dailyBudget * MACRO_RATIOS.protein / MACRO_KCAL_PER_GRAM.protein),
    fatG: Math.round(dailyBudget * MACRO_RATIOS.fat / MACRO_KCAL_PER_GRAM.fat)
  }
}

/**
 * 手动运动消耗估算：体重kg × MET × 小时
 */
function estimateExerciseCalories(weightKg, exerciseType, durationMin) {
  const met = MET_VALUES[exerciseType] || 5.0
  return Math.round(weightKg * met * (durationMin / 60))
}

/**
 * 步数消耗：超出6000步部分 × 0.04 kcal
 */
function estimateStepCalories(totalSteps) {
  const extraSteps = Math.max(totalSteps - STEP_BASELINE, 0)
  return Math.round(extraSteps * STEP_CALORIE_COEFFICIENT)
}

/**
 * 根据食物和重量计算实际摄入营养素
 */
function calcFoodPortion(foodItem, weightGram) {
  const ratio = weightGram / 100
  return {
    kcal: Math.round(foodItem.kcal_per_100g * ratio),
    carbG: Math.round(foodItem.carb_per_100g * ratio * 10) / 10,
    proteinG: Math.round(foodItem.protein_per_100g * ratio * 10) / 10,
    fatG: Math.round(foodItem.fat_per_100g * ratio * 10) / 10
  }
}

module.exports = {
  calcBMR,
  calcTDEE,
  calcDailyBudget,
  calcMacroTargets,
  estimateExerciseCalories,
  estimateStepCalories,
  calcFoodPortion
}
