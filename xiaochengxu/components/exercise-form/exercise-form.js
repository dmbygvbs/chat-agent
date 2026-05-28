const { EXERCISE_TYPES } = require('../../data/constants')
const { estimateExerciseCalories } = require('../../utils/nutrition')
const { getUser } = require('../../data/dal')

Component({
  properties: {},
  data: {
    exerciseTypes: EXERCISE_TYPES,
    selectedType: 'aerobic',
    durationMin: '',
    estimatedKcal: 0
  },
  methods: {
    onTypeChange(e) {
      const type = e.currentTarget.dataset.type
      this.setData({ selectedType: type })
      this._calcEstimate()
    },
    onDurationInput(e) {
      const val = e.detail.value
      this.setData({ durationMin: val })
      this._calcEstimate()
    },
    _calcEstimate() {
      const user = getUser()
      const weight = user ? user.current_weight_kg : 65
      const dur = parseInt(this.data.durationMin) || 0
      if (dur > 0) {
        const kcal = estimateExerciseCalories(weight, this.data.selectedType, dur)
        this.setData({ estimatedKcal: kcal })
      } else {
        this.setData({ estimatedKcal: 0 })
      }
    },
    onSubmit() {
      const dur = parseInt(this.data.durationMin) || 0
      if (dur <= 0) return
      this.triggerEvent('submit', {
        exerciseType: this.data.selectedType,
        durationMin: dur,
        estimatedKcal: this.data.estimatedKcal
      })
      this.setData({ durationMin: '', estimatedKcal: 0 })
    }
  }
})
