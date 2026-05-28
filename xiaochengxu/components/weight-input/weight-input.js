const { calcFoodPortion } = require('../../utils/nutrition')

Component({
  properties: {
    visible: { type: Boolean, value: false },
    food: { type: Object, value: null }
  },
  data: { weightStr: '', estimatedKcal: 0 },
  observers: {
    'visible': function(val) {
      if (val) this.setData({ weightStr: '', estimatedKcal: 0 })
    }
  },
  methods: {
    onClose() { this.triggerEvent('close') },
    onDigit(e) {
      let str = this.data.weightStr + e.currentTarget.dataset.digit
      if (str.length > 1 && str[0] === '0' && str[1] !== '.') str = str.substring(1)
      this.setData({ weightStr: str })
      this._updateEstimate(str)
    },
    onDot() {
      const str = this.data.weightStr
      if (str.includes('.') || str === '') return
      this.setData({ weightStr: str + '.' })
    },
    onBackspace() {
      const str = this.data.weightStr.slice(0, -1)
      this.setData({ weightStr: str })
      this._updateEstimate(str)
    },
    onConfirm() {
      const weightG = parseFloat(this.data.weightStr)
      const food = this.properties.food || this.data.food
      if (!weightG || weightG <= 0 || !food) return
      const nutrition = calcFoodPortion(food, weightG)
      this.triggerEvent('confirmWeight', { food, weightG, ...nutrition })
    },
    _updateEstimate(str) {
      const w = parseFloat(str) || 0
      if (w > 0 && this.data.food) {
        this.setData({ estimatedKcal: Math.round(this.data.food.kcal_per_100g * w / 100) })
      } else {
        this.setData({ estimatedKcal: 0 })
      }
    },
    onPanelTap() {}
  }
})
