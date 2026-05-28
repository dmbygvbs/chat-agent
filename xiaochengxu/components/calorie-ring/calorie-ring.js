Component({
  properties: {
    percent: { type: Number, value: 0 },
    remainingKcal: { type: Number, value: 0 },
    intakeKcal: { type: Number, value: 0 },
    budgetKcal: { type: Number, value: 2000 },
    exerciseKcal: { type: Number, value: 0 },
    size: { type: Number, value: 400 },
    lineWidth: { type: Number, value: 24 }
  },
  data: {
    _ctx: null,
    _width: 0,
    _height: 0
  },
  observers: {
    'percent,remainingKcal,intakeKcal,budgetKcal,exerciseKcal': function() {
      this._draw()
    }
  },
  lifetimes: {
    attached() {
      this._initCanvas()
    }
  },
  methods: {
    _initCanvas() {
      const query = this.createSelectorQuery()
      query.select('#calorieCanvas')
        .fields({ node: true, size: true })
        .exec((res) => {
          if (!res || !res[0]) return
          const canvas = res[0].node
          const ctx = canvas.getContext('2d')
          const dpr = wx.getSystemInfoSync().pixelRatio
          canvas.width = res[0].width * dpr
          canvas.height = res[0].height * dpr
          ctx.scale(dpr, dpr)
          this.setData({ _ctx: ctx, _width: res[0].width, _height: res[0].height })
          this._draw()
        })
    },
    _draw() {
      const ctx = this.data._ctx
      if (!ctx) return
      const w = this.data._width
      const h = this.data._height
      if (!w || !h) return

      const cx = w / 2
      const cy = h / 2
      const ringRadius = Math.min(w, h) / 2 - 40
      const lw = this.data.lineWidth
      const percent = Math.min(this.data.percent, 150)

      ctx.clearRect(0, 0, w, h)

      // 背景环
      ctx.beginPath()
      ctx.arc(cx, cy, ringRadius, Math.PI * 0.75, Math.PI * 2.25)
      ctx.strokeStyle = '#EEF1F5'
      ctx.lineWidth = lw
      ctx.lineCap = 'round'
      ctx.stroke()

      // 进度弧
      const arcLen = Math.PI * 1.5
      const progress = Math.min(percent / 100, 1)
      const endAngle = Math.PI * 0.75 + arcLen * progress

      const isOver = percent > 100
      const grad = ctx.createLinearGradient(cx - ringRadius, cy, cx + ringRadius, cy)
      if (isOver) {
        grad.addColorStop(0, '#FFB74D')
        grad.addColorStop(1, '#FF7B7B')
      } else {
        grad.addColorStop(0, '#6ECF8F')
        grad.addColorStop(1, '#4CB878')
      }

      ctx.beginPath()
      ctx.arc(cx, cy, ringRadius, Math.PI * 0.75, endAngle)
      ctx.strokeStyle = grad
      ctx.lineWidth = lw
      ctx.lineCap = 'round'
      ctx.stroke()

      // 外圈光点（运动消耗）
      if (this.data.exerciseKcal > 0) {
        const dotCount = 20
        const dotRadius = ringRadius + lw + 8
        const exerciseRatio = Math.min(this.data.exerciseKcal / this.data.budgetKcal, 0.5)
        const litDots = Math.ceil(dotCount * exerciseRatio)
        for (let i = 0; i < dotCount; i++) {
          const angle = Math.PI * 0.75 + (arcLen * i / dotCount)
          const dx = cx + Math.cos(angle) * dotRadius
          const dy = cy + Math.sin(angle) * dotRadius
          ctx.beginPath()
          ctx.arc(dx, dy, 3, 0, Math.PI * 2)
          ctx.fillStyle = i < litDots ? '#6ECF8F' : '#E0E4E8'
          ctx.fill()
        }
      }

      // 中心文字
      const remaining = this.data.remainingKcal
      const displayVal = remaining

      ctx.fillStyle = isOver ? '#FF7B7B' : '#6ECF8F'
      ctx.font = `bold ${ringRadius * 0.52}px sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText(String(Math.round(displayVal)), cx, cy - 10)

      // 副标题
      ctx.fillStyle = '#96A3B6'
      ctx.font = `${ringRadius * 0.16}px sans-serif`
      ctx.fillText('剩余 kcal', cx, cy + ringRadius * 0.28)

      // 底部已摄入/预算
      ctx.fillStyle = '#96A3B6'
      ctx.font = `${ringRadius * 0.13}px sans-serif`
      ctx.fillText(`已摄入 ${Math.round(this.data.intakeKcal)} / ${this.data.budgetKcal}`, cx, cy + ringRadius * 0.5)
    }
  }
})
