const { getUser, getDietRecords, getDietRecordsByMeal, addDietRecord, deleteDietRecord, getDietStats,
  getExerciseRecords, addExerciseRecord, deleteExerciseRecord, getExerciseStats, getDaySummary, updateStreak
} = require('../../data/dal')
const { getToday, getWeekDay, formatDisplayDate } = require('../../utils/date-util')
const { estimateStepCalories, calcMacroTargets } = require('../../utils/nutrition')
const { MEAL_TYPES } = require('../../data/constants')

Component({
  data: {
    activeTab: 'diet',
    selectedDate: getToday(),
    selectedWeekDay: '',

    // 饮食标签
    mealTypes: MEAL_TYPES,
    mealData: {},
    dietStats: { intakeKcal: 0, budgetKcal: 2000, carbG: 0, targetCarbG: 250, proteinG: 0, targetProteinG: 125, fatG: 0, targetFatG: 55 },

    // 食物搜索
    showFoodSearch: false,
    searchTargetMeal: '',

    // 重量输入
    showWeightInput: false,
    selectedFood: null,

    // 运动标签
    todaySteps: 0,
    stepCalories: 0,
    exerciseList: [],
    exerciseTotalKcal: 0
  },

  lifetimes: {
    attached() {
      const today = getToday()
      this.setData({
        selectedDate: today,
        selectedWeekDay: getWeekDay(today)
      })
    },
    ready() {
      // ready 阶段页面参数已就绪，可靠读取 tab
      const pages = getCurrentPages()
      const page = pages[pages.length - 1]
      const tab = (page && page.options && page.options.tab) || 'diet'
      this.setData({ activeTab: tab })
      this._loadData()
    }
  },

  methods: {
    _loadData() {
      const date = this.data.selectedDate
      const meals = {}
      MEAL_TYPES.forEach(m => {
        meals[m.key] = {
          foods: getDietRecordsByMeal(date, m.key).map(r => ({
            id: r.id, food_name: r.food_name, weight_g: r.weight_g, kcal: r.kcal,
            carb_g: r.carb_g, protein_g: r.protein_g, fat_g: r.fat_g
          })),
          expanded: m.key !== 'snack'
        }
      })

      const summary = getDaySummary(date)
      const exerciseRecords = getExerciseRecords(date)
      const stepsData = wx.getStorageSync('today_steps')
      const today = getToday()
      const todaySteps = (stepsData && stepsData.date === today) ? stepsData.steps : 0

      this.setData({
        mealData: meals,
        dietStats: {
          intakeKcal: summary.intakeKcal,
          budgetKcal: summary.budgetKcal,
          carbG: summary.carbG,
          targetCarbG: summary.targetCarbG,
          proteinG: summary.proteinG,
          targetProteinG: summary.targetProteinG,
          fatG: summary.fatG,
          targetFatG: summary.targetFatG
        },
        todaySteps,
        stepCalories: estimateStepCalories(todaySteps),
        exerciseList: exerciseRecords.map(r => ({
          id: r.id, exercise_type: r.exercise_type, exercise_name: r.exercise_name,
          duration_min: r.duration_min, estimated_kcal: r.estimated_kcal
        })),
        exerciseTotalKcal: exerciseRecords.reduce((s, r) => s + r.estimated_kcal, 0)
      })
    },

    // 日期切换
    onDateChange(e) {
      const { date, direction } = e.detail
      if (direction === 'next' && date > getToday()) return
      this.setData({
        selectedDate: date,
        selectedWeekDay: getWeekDay(date)
      })
      this._loadData()
    },

    // 标签切换
    onTabChange(e) {
      const tab = e.currentTarget.dataset.tab
      this.setData({ activeTab: tab })
    },

    // 餐段操作
    onAddFood(e) {
      this.setData({
        showFoodSearch: true,
        searchTargetMeal: e.detail.mealType
      })
    },

    onDeleteFood(e) {
      const { foodId } = e.detail
      deleteDietRecord(foodId)
      updateStreak()
      this._loadData()
    },

    // 食物搜索
    onCloseFoodSearch() {
      this.setData({ showFoodSearch: false })
    },

    onSelectFood(e) {
      const { food, mealType } = e.detail
      this.setData({
        showFoodSearch: false,
        showWeightInput: true,
        selectedFood: food,
        searchTargetMeal: mealType
      })
    },

    onCloseWeightInput() {
      this.setData({ showWeightInput: false, selectedFood: null })
    },

    onConfirmWeight(e) {
      const { food, weightG, kcal, carbG, proteinG, fatG } = e.detail
      addDietRecord({
        meal_type: this.data.searchTargetMeal,
        food_name: food.name,
        food_id: food.id,
        weight_g: weightG,
        kcal,
        carb_g: carbG,
        protein_g: proteinG,
        fat_g: fatG,
        record_date: this.data.selectedDate
      })
      updateStreak()
      this.setData({ showWeightInput: false, selectedFood: null })
      this._loadData()
    },

    // 运动
    onExerciseSubmit(e) {
      const { exerciseType, durationMin, estimatedKcal } = e.detail
      const typeLabels = { aerobic: '有氧运动', strength: '力量训练', mixed: '混合运动' }
      addExerciseRecord({
        exercise_type: exerciseType,
        exercise_name: typeLabels[exerciseType] || exerciseType,
        duration_min: durationMin,
        estimated_kcal: estimatedKcal,
        record_date: this.data.selectedDate
      })
      updateStreak()
      this._loadData()
    },

    onDeleteExercise(e) {
      const { id } = e.currentTarget.dataset
      deleteExerciseRecord(id)
      this._loadData()
    }
  }
})
