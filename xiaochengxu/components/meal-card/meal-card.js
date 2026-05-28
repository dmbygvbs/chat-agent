Component({
  properties: {
    mealType: { type: String, value: 'breakfast' },
    mealLabel: { type: String, value: '' },
    foods: { type: Array, value: [] },
    expanded: { type: Boolean, value: true }
  },
  data: {
    totalKcal: 0
  },
  observers: {
    'foods': function(foods) {
      const total = (foods || []).reduce(function(s, f) { return s + f.kcal }, 0)
      this.setData({ totalKcal: total })
    }
  },
  methods: {
    onToggle() {
      this.setData({ expanded: !this.data.expanded })
      this.triggerEvent('toggle')
    },
    onAddFood() {
      this.triggerEvent('addFood', { mealType: this.data.mealType })
    },
    onDeleteFood(e) {
      const { id } = e.currentTarget.dataset
      this.triggerEvent('deleteFood', { foodId: id })
    },
    onFoodTap(e) {
      const { food } = e.currentTarget.dataset
      this.triggerEvent('foodTap', { food })
    }
  }
})
