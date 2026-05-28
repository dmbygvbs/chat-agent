# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

"轻减" — 数据终端式极简减脂微信小程序。AppID: `wx28e16d4e04f1cc90`.

## Build & Development

微信小程序没有 CLI 构建管线。所有开发、预览、调试通过**微信开发者工具**完成。打开项目根目录即可编译运行。

- [project.config.json](project.config.json) — 共享项目配置（appid、编译设置等）
- [project.private.config.json](project.private.config.json) — 本地私有配置（gitignored）

## Architecture

### Renderer & Framework

使用 **Skyline** 渲染器 + **glass-easel** 组件框架（下一代渲染栈，非 WebView）。Skyline 注意点：
- 默认 `display: block`、`box-sizing: content-box`
- Canvas 必须用 `<canvas type="2d">`
- 部分 CSS 特性不支持（如 `backdrop-filter`）
- SDK 版本锁定 3.0.0–15.255.255

### Navigation

`"navigationStyle": "custom"`，系统导航栏隐藏。`navigation-bar` 组件已在 [app.json](app.json) 中全局注册，所有页面可直接使用。

### Page Pattern

页面使用 `Component()` 构造器（非旧式 `Page()`）。`lifetimes.attached()` 替代 `onLoad`。

### Data Layer

**无后端 / 无云开发**，数据全部使用 `wx.Storage` 本地存储。

| 模块 | 路径 | 说明 |
|------|------|------|
| DAL | [data/dal.js](data/dal.js) | 所有 CRUD 操作入口：user, weight_log, diet_record, exercise_record, food 搜索, 每日汇总 |
| 常量 | [data/constants.js](data/constants.js) | 活动系数、MET值、营养素比例、安全下限等 |
| 食物库 | [data/food-library.js](data/food-library.js) | 约 90 种预置中餐食物营养数据（每100g），首次启动自动初始化 |

### Algorithm Modules

| 模块 | 路径 | 核心函数 |
|------|------|------|
| 营养计算 | [utils/nutrition.js](utils/nutrition.js) | `calcBMR()`, `calcTDEE()`, `calcDailyBudget()`, `calcMacroTargets()`, `estimateExerciseCalories()`, `estimateStepCalories()`, `calcFoodPortion()` |
| 日期工具 | [utils/date-util.js](utils/date-util.js) | `formatDate()`, `getToday()`, `getWeekDay()`, `addDays()`, `diffDays()`, `getDateRange()` |
| 预测 | [utils/predict.js](utils/predict.js) | `predictTargetDate()` — 基于累计热量缺口，≥7天数据开始预测 |
| 数字动画 | [utils/number-anim.js](utils/number-anim.js) | `animateNumber()` — ease-out cubic 数字滚动效果 |
| ID生成 | [utils/id-generator.js](utils/id-generator.js) | `generateId()` |

### Pages

| 页面 | 路径 | 功能 |
|------|------|------|
| 仪表盘 | [pages/index/](pages/index/) | 热量环、步数/运动消耗、体重趋势卡、浮动按钮 |
| 记录舱 | [pages/record/](pages/record/) | 饮食记录（四餐+食物搜索）+ 运动记录（手动录入+步数） |
| 核心 | [pages/profile/](pages/profile/) | 用户数据设置、BMR/TDEE计算、提醒开关、周报导出、免责声明 |
| 体重详情 | [pages/weight-detail/](pages/weight-detail/) | 折线图、数据录入/补录、预测达标日期、历史列表 |

### Components (all in [components/](components/))

| 组件 | 用途 |
|------|------|
| `navigation-bar` | 自定义导航栏（已有） |
| `calorie-ring` | Canvas 热量环进度（圆弧+中心数字+外圈光点） |
| `line-chart` | Canvas 折线图（数据线+目标虚线+预测线+网格），支持 mini 模式 |
| `date-switcher` | 日期左右切换器 |
| `stat-card` | 数据展示卡片（标签+数值+单位+发光色） |
| `meal-card` | 可折叠餐段卡片（食物列表+添加） |
| `floating-button` | 六边形浮动按钮（展开菜单） |
| `nutrient-bar` | 底部营养素进度条（热量+碳蛋脂三色进度） |
| `hex-loading` | 六边形脉冲加载动画 |
| `exercise-form` | 运动类型选择+时长输入+消耗估算 |
| `food-search` | 底部滑出食物搜索面板（搜索+分类筛选+防抖） |
| `weight-input` | 食物重量输入弹窗（自定义数字键盘+实时热量估算） |

### Core Algorithm Details

- **BMR**: Mifflin-St Jeor 公式（男: 10W+6.25H-5A+5, 女: 10W+6.25H-5A-161）
- **TDEE** = BMR × 活动系数 (1.2/1.375/1.55/1.725)
- **每日预算** = TDEE - 500 kcal，安全下限：男≥1500，女≥1200
- **营养素目标**: 碳水50%（4kcal/g），蛋白25%（4kcal/g），脂肪25%（9kcal/g）
- **运动消耗**: 体重×MET（有氧6.0/力量4.5/混合5.0）×小时
- **步数消耗**: max(步数-6000, 0) × 0.04 kcal
- **达标预测**: 累计净缺口 / 记录天数 = 日均缺口 → 还需减重×7700 / 日均缺口

### Visual Style

深色科技风（数据终端/飞船仪表盘感）：
- 背景 `#0B0E14`，卡片 `rgba(20,30,50,0.8)`
- 主色青 `#00E5FF`，辅助紫 `#B388FF`，蓝 `#448AFF`，警告橙 `#FF9100`
- CSS 变量定义在 [app.wxss](app.wxss) 顶部，组件通过 `styleIsolation: "apply-shared"` 继承
