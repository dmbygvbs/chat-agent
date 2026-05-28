// 活动系数
const ACTIVITY_MULTIPLIERS = {
  sedentary: 1.2,
  light: 1.375,
  moderate: 1.55,
  active: 1.725
}

const ACTIVITY_LABELS = {
  sedentary: '久坐不动',
  light: '轻度活动',
  moderate: '中度活动',
  active: '高度活跃'
}

// MET 运动系数
const MET_VALUES = {
  aerobic: 6.0,
  strength: 4.5,
  mixed: 5.0
}

// 营养素供能比
const MACRO_RATIOS = {
  carb: 0.50,
  protein: 0.25,
  fat: 0.25
}

// 每克营养素热量
const MACRO_KCAL_PER_GRAM = {
  carb: 4,
  protein: 4,
  fat: 9
}

// 减重常量
const KCAL_PER_KG_FAT = 7700
const STEP_CALORIE_COEFFICIENT = 0.04
const STEP_BASELINE = 6000
const CALORIE_DEFICIT = 500
const MIN_BUDGET_MALE = 1500
const MIN_BUDGET_FEMALE = 1200
const MIN_DAYS_FOR_PREDICTION = 7

// 餐段
const MEAL_TYPES = [
  { key: 'breakfast', label: '早餐' },
  { key: 'lunch', label: '午餐' },
  { key: 'dinner', label: '晚餐' },
  { key: 'snack', label: '加餐' }
]

// 运动类型
const EXERCISE_TYPES = [
  { key: 'aerobic', label: '有氧运动' },
  { key: 'strength', label: '力量训练' },
  { key: 'mixed', label: '混合运动' }
]

// 食物分类
const FOOD_CATEGORIES = [
  { key: 'staple', label: '主食' },
  { key: 'meat', label: '肉类' },
  { key: 'vegetable', label: '蔬菜' },
  { key: 'fruit', label: '水果' },
  { key: 'dairy', label: '奶制品' },
  { key: 'snack', label: '零食' },
  { key: 'beverage', label: '饮品' },
  { key: 'other', label: '其他' }
]

// 输入校验范围
const VALIDATION = {
  weight: { min: 30, max: 300 },
  height: { min: 100, max: 250 },
  age: { min: 10, max: 100 }
}

module.exports = {
  ACTIVITY_MULTIPLIERS,
  ACTIVITY_LABELS,
  MET_VALUES,
  MACRO_RATIOS,
  MACRO_KCAL_PER_GRAM,
  KCAL_PER_KG_FAT,
  STEP_CALORIE_COEFFICIENT,
  STEP_BASELINE,
  CALORIE_DEFICIT,
  MIN_BUDGET_MALE,
  MIN_BUDGET_FEMALE,
  MIN_DAYS_FOR_PREDICTION,
  MEAL_TYPES,
  EXERCISE_TYPES,
  FOOD_CATEGORIES,
  VALIDATION
}
