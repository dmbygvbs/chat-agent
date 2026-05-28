Component({
  properties: {
    label: { type: String, value: '' },
    value: { type: String, value: '--' },
    unit: { type: String, value: '' },
    icon: { type: String, value: '' },
    color: { type: String, value: '#00E5FF' },
    showBreathe: { type: Boolean, value: false }
  },
  methods: {
    onTap() {
      this.triggerEvent('tap')
    }
  }
})
