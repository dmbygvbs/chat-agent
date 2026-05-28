Component({
  properties: {
    stats: { type: Object, value: {} },
    collapsed: { type: Boolean, value: true }
  },
  methods: {
    onToggle() {
      this.setData({ collapsed: !this.data.collapsed })
      this.triggerEvent('toggle')
    }
  }
})
