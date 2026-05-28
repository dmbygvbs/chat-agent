Component({
  properties: {
    labels: { type: Array, value: [] },
    values: { type: Array, value: [] },
    targetLine: { type: Number, value: 0 },
    predictionValues: { type: Array, value: [] },
    predictionLabels: { type: Array, value: [] },
    color: { type: String, value: '#6ECF8F' },
    height: { type: Number, value: 500 },
    showGrid: { type: Boolean, value: true },
    mini: { type: Boolean, value: false }
  },
  data: {
    _ctx: null,
    _width: 0,
    _height: 0,
    touchedPoint: null
  },
  observers: {
    'values,labels': function() { this._draw() }
  },
  lifetimes: {
    attached() { setTimeout(() => this._initCanvas(), 100) }
  },
  methods: {
    _initCanvas() {
      const query = this.createSelectorQuery()
      query.select('#lineChartCanvas')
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
      const W = this.data._width
      const H = this.data._height
      if (!W || !H) return

      const values = this.data.values
      const labels = this.data.labels
      if (!values || values.length === 0) {
        ctx.clearRect(0, 0, W, H)
        ctx.fillStyle = '#96A3B6'
        ctx.font = '24rpx sans-serif'
        ctx.textAlign = 'center'
        ctx.fillText('暂无数据', W / 2, H / 2)
        return
      }

      const margin = { top: 20, right: 20, bottom: this.data.mini ? 20 : 40, left: this.data.mini ? 20 : 50 }
      const chartW = W - margin.left - margin.right
      const chartH = H - margin.top - margin.bottom

      // Y 轴范围
      const allVals = [...values]
      if (this.data.targetLine) allVals.push(this.data.targetLine)
      if (this.data.predictionValues) allVals.push(...this.data.predictionValues)
      const minVal = Math.min(...allVals)
      const maxVal = Math.max(...allVals)
      const padding = Math.max((maxVal - minVal) * 0.2, 2)
      const yMin = minVal - padding
      const yMax = maxVal + padding
      const yRange = yMax - yMin

      const xStep = values.length > 1 ? chartW / (values.length - 1) : chartW
      const toX = (i) => margin.left + i * xStep
      const toY = (v) => margin.top + chartH - ((v - yMin) / yRange) * chartH

      ctx.clearRect(0, 0, W, H)

      // 网格线
      if (this.data.showGrid) {
        const gridLines = 5
        for (let i = 0; i <= gridLines; i++) {
          const y = margin.top + (chartH / gridLines) * i
          const val = yMax - (yRange / gridLines) * i
          ctx.beginPath()
          ctx.moveTo(margin.left, y)
          ctx.lineTo(margin.left + chartW, y)
          ctx.strokeStyle = '#EEF1F5'
          ctx.lineWidth = 1
          ctx.stroke()

          if (!this.data.mini) {
            ctx.fillStyle = '#96A3B6'
            ctx.font = '10px sans-serif'
            ctx.textAlign = 'right'
            ctx.fillText(val.toFixed(1), margin.left - 6, y + 4)
          }
        }
      }

      // X 轴标签
      if (!this.data.mini && labels.length > 0) {
        ctx.fillStyle = '#96A3B6'
        ctx.font = '10px sans-serif'
        ctx.textAlign = 'center'
        const labelStep = Math.max(1, Math.floor(labels.length / 5))
        for (let i = 0; i < labels.length; i += labelStep) {
          const lbl = labels[i]
          // 缩短日期显示
          const short = lbl.length > 5 ? lbl.substring(5) : lbl
          ctx.fillText(short, toX(i), H - 4)
        }
      }

      // 目标线（虚线）
      if (this.data.targetLine > 0) {
        const ty = toY(this.data.targetLine)
        ctx.beginPath()
        ctx.setLineDash([6, 4])
        ctx.moveTo(margin.left, ty)
        ctx.lineTo(margin.left + chartW, ty)
        ctx.strokeStyle = '#C0C8D4'
        ctx.lineWidth = 1
        ctx.stroke()
        ctx.setLineDash([])

        if (!this.data.mini) {
          ctx.fillStyle = '#96A3B6'
          ctx.font = '9px sans-serif'
          ctx.textAlign = 'left'
          ctx.fillText(`目标 ${this.data.targetLine}`, margin.left + chartW - 60, ty - 6)
        }
      }

      // 渐变填充
      ctx.beginPath()
      ctx.moveTo(toX(0), margin.top + chartH)
      for (let i = 0; i < values.length; i++) {
        ctx.lineTo(toX(i), toY(values[i]))
      }
      ctx.lineTo(toX(values.length - 1), margin.top + chartH)
      ctx.closePath()
      const fillGrad = ctx.createLinearGradient(0, margin.top, 0, margin.top + chartH)
      fillGrad.addColorStop(0, 'rgba(110, 207, 143, 0.25)')
      fillGrad.addColorStop(1, 'rgba(110, 207, 143, 0.02)')
      ctx.fillStyle = fillGrad
      ctx.fill()

      // 数据线
      ctx.beginPath()
      for (let i = 0; i < values.length; i++) {
        const x = toX(i), y = toY(values[i])
        if (i === 0) ctx.moveTo(x, y)
        else ctx.lineTo(x, y)
      }
      ctx.strokeStyle = this.data.color
      ctx.lineWidth = 2.5
      ctx.stroke()

      // 数据点
      for (let i = 0; i < values.length; i++) {
        const x = toX(i), y = toY(values[i])
        ctx.beginPath()
        ctx.arc(x, y, this.data.mini ? 2 : 4, 0, Math.PI * 2)
        ctx.fillStyle = '#FFFFFF'
        ctx.fill()
        ctx.strokeStyle = this.data.color
        ctx.lineWidth = 2
        ctx.stroke()
      }

      // 预测线（虚线+小点）
      if (this.data.predictionValues && this.data.predictionValues.length > 0) {
        const predValues = this.data.predictionValues
        const startIdx = values.length
        ctx.beginPath()
        ctx.setLineDash([4, 6])
        for (let i = 0; i < predValues.length; i++) {
          const x = toX(startIdx + i)
          const y = toY(predValues[i])
          if (i === 0) ctx.moveTo(x, y)
          else ctx.lineTo(x, y)
        }
        ctx.strokeStyle = '#FFB74D'
        ctx.lineWidth = 1.5
        ctx.stroke()
        ctx.setLineDash([])

        // 预测点
        for (let i = 0; i < predValues.length; i++) {
          const x = toX(startIdx + i)
          const y = toY(predValues[i])
          ctx.beginPath()
          ctx.arc(x, y, 3, 0, Math.PI * 2)
          ctx.fillStyle = '#FFB74D'
          ctx.fill()
        }
      }
    }
  }
})
