const { searchFood } = require('../../data/dal')
const { FOOD_CATEGORIES } = require('../../data/constants')

Component({
  properties: {
    visible: { type: Boolean, value: false },
    mealType: { type: String, value: '' }
  },
  data: {
    keyword: '',
    results: [],
    categories: FOOD_CATEGORIES,
    activeCategory: ''
  },
  observers: {
    'visible': function(val) {
      if (val) {
        this.setData({ keyword: '', results: [], activeCategory: '' })
      }
    }
  },
  methods: {
    onClose() { this.triggerEvent('close') },
    onSearchInput(e) {
      const keyword = e.detail.value
      this.setData({ keyword, activeCategory: '' })
      if (this._timer) clearTimeout(this._timer)
      if (!keyword.trim()) { this.setData({ results: [] }); return }
      this._timer = setTimeout(() => {
        this.setData({ results: searchFood(keyword) })
      }, 300)
    },
    onCategoryTap(e) {
      const cat = e.currentTarget.dataset.category
      if (cat === this.data.activeCategory) {
        this.setData({ activeCategory: '', results: [], keyword: '' }); return
      }
      this.setData({ activeCategory: cat, keyword: '' })
      const all = searchFood('')
      this.setData({ results: all.filter(f => f.category === cat) })
    },
    onSelectFood(e) {
      const id = e.currentTarget.dataset.id
      const food = this.data.results.find(f => f.id === id)
      if (!food) return
      this.triggerEvent('selectFood', { food, mealType: this.data.mealType })
    },
    onPanelTap() {}
  }
})
