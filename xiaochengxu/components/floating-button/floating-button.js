Component({
  properties: {
    expanded: { type: Boolean, value: false }
  },
  methods: {
    onToggle() {
      const next = !this.data.expanded
      this.setData({ expanded: next })
      this.triggerEvent('toggle', { expanded: next })
    },
    onSelect(e) {
      const { action } = e.currentTarget.dataset
      this.setData({ expanded: false })
      this.triggerEvent('select', { action })
    },
    onBackdrop() {
      this.setData({ expanded: false })
      this.triggerEvent('toggle', { expanded: false })
    }
  }
})
