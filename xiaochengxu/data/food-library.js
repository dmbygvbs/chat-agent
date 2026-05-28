const { generateId } = require('../utils/id-generator')

// 预置食物库（每100g营养数据）
// 数据来源参考中国食物成分表
const PRESET_FOODS = [
  // === 主食 (staple) ===
  { name: '白米饭', category: 'staple', kcal_per_100g: 116, carb_per_100g: 25.9, protein_per_100g: 2.6, fat_per_100g: 0.3 },
  { name: '馒头', category: 'staple', kcal_per_100g: 223, carb_per_100g: 44.2, protein_per_100g: 7.0, fat_per_100g: 1.1 },
  { name: '面条(煮)', category: 'staple', kcal_per_100g: 110, carb_per_100g: 24.3, protein_per_100g: 3.6, fat_per_100g: 0.3 },
  { name: '全麦面包', category: 'staple', kcal_per_100g: 246, carb_per_100g: 43.1, protein_per_100g: 10.4, fat_per_100g: 3.4 },
  { name: '燕麦片', category: 'staple', kcal_per_100g: 377, carb_per_100g: 66.3, protein_per_100g: 13.5, fat_per_100g: 6.7 },
  { name: '红薯', category: 'staple', kcal_per_100g: 86, carb_per_100g: 20.1, protein_per_100g: 1.6, fat_per_100g: 0.1 },
  { name: '玉米', category: 'staple', kcal_per_100g: 112, carb_per_100g: 22.8, protein_per_100g: 4.0, fat_per_100g: 1.2 },
  { name: '小米粥', category: 'staple', kcal_per_100g: 46, carb_per_100g: 8.4, protein_per_100g: 1.4, fat_per_100g: 0.7 },
  { name: '糙米饭', category: 'staple', kcal_per_100g: 123, carb_per_100g: 25.6, protein_per_100g: 2.7, fat_per_100g: 0.9 },
  { name: '土豆', category: 'staple', kcal_per_100g: 81, carb_per_100g: 17.8, protein_per_100g: 2.0, fat_per_100g: 0.2 },
  { name: '紫薯', category: 'staple', kcal_per_100g: 82, carb_per_100g: 18.3, protein_per_100g: 1.8, fat_per_100g: 0.2 },
  { name: '饺子(猪肉)', category: 'staple', kcal_per_100g: 210, carb_per_100g: 26.0, protein_per_100g: 7.8, fat_per_100g: 8.5 },
  { name: '包子(猪肉)', category: 'staple', kcal_per_100g: 227, carb_per_100g: 28.0, protein_per_100g: 8.0, fat_per_100g: 10.0 },

  // === 肉类 (meat) ===
  { name: '鸡胸肉', category: 'meat', kcal_per_100g: 133, carb_per_100g: 0.6, protein_per_100g: 31.0, fat_per_100g: 1.2 },
  { name: '鸡腿肉', category: 'meat', kcal_per_100g: 181, carb_per_100g: 0.6, protein_per_100g: 20.0, fat_per_100g: 11.0 },
  { name: '鸡翅', category: 'meat', kcal_per_100g: 194, carb_per_100g: 0.8, protein_per_100g: 18.0, fat_per_100g: 13.0 },
  { name: '猪瘦肉', category: 'meat', kcal_per_100g: 143, carb_per_100g: 1.5, protein_per_100g: 20.3, fat_per_100g: 6.2 },
  { name: '猪五花肉', category: 'meat', kcal_per_100g: 395, carb_per_100g: 0.9, protein_per_100g: 10.0, fat_per_100g: 37.0 },
  { name: '猪排骨', category: 'meat', kcal_per_100g: 264, carb_per_100g: 0.6, protein_per_100g: 18.3, fat_per_100g: 20.4 },
  { name: '牛肉(瘦)', category: 'meat', kcal_per_100g: 125, carb_per_100g: 0.2, protein_per_100g: 22.6, fat_per_100g: 3.4 },
  { name: '牛腩', category: 'meat', kcal_per_100g: 158, carb_per_100g: 0.8, protein_per_100g: 20.5, fat_per_100g: 8.0 },
  { name: '羊肉', category: 'meat', kcal_per_100g: 203, carb_per_100g: 0.6, protein_per_100g: 19.0, fat_per_100g: 14.0 },
  { name: '鸭肉', category: 'meat', kcal_per_100g: 240, carb_per_100g: 0.2, protein_per_100g: 15.5, fat_per_100g: 19.7 },
  { name: '猪肝', category: 'meat', kcal_per_100g: 129, carb_per_100g: 5.0, protein_per_100g: 19.3, fat_per_100g: 3.5 },
  { name: '火腿肠', category: 'meat', kcal_per_100g: 212, carb_per_100g: 6.0, protein_per_100g: 12.0, fat_per_100g: 15.0 },

  // === 蔬菜 (vegetable) ===
  { name: '西兰花', category: 'vegetable', kcal_per_100g: 34, carb_per_100g: 4.3, protein_per_100g: 2.8, fat_per_100g: 0.4 },
  { name: '菠菜', category: 'vegetable', kcal_per_100g: 23, carb_per_100g: 2.8, protein_per_100g: 2.9, fat_per_100g: 0.4 },
  { name: '番茄', category: 'vegetable', kcal_per_100g: 18, carb_per_100g: 3.2, protein_per_100g: 0.9, fat_per_100g: 0.2 },
  { name: '黄瓜', category: 'vegetable', kcal_per_100g: 16, carb_per_100g: 2.9, protein_per_100g: 0.7, fat_per_100g: 0.2 },
  { name: '胡萝卜', category: 'vegetable', kcal_per_100g: 39, carb_per_100g: 8.8, protein_per_100g: 1.0, fat_per_100g: 0.2 },
  { name: '大白菜', category: 'vegetable', kcal_per_100g: 13, carb_per_100g: 2.1, protein_per_100g: 1.3, fat_per_100g: 0.2 },
  { name: '芹菜', category: 'vegetable', kcal_per_100g: 14, carb_per_100g: 1.8, protein_per_100g: 0.8, fat_per_100g: 0.1 },
  { name: '豆芽', category: 'vegetable', kcal_per_100g: 18, carb_per_100g: 2.1, protein_per_100g: 2.1, fat_per_100g: 0.3 },
  { name: '生菜', category: 'vegetable', kcal_per_100g: 15, carb_per_100g: 2.0, protein_per_100g: 1.4, fat_per_100g: 0.3 },
  { name: '茄子', category: 'vegetable', kcal_per_100g: 21, carb_per_100g: 3.5, protein_per_100g: 1.0, fat_per_100g: 0.2 },
  { name: '青椒', category: 'vegetable', kcal_per_100g: 20, carb_per_100g: 3.8, protein_per_100g: 0.9, fat_per_100g: 0.2 },
  { name: '洋葱', category: 'vegetable', kcal_per_100g: 39, carb_per_100g: 9.0, protein_per_100g: 1.1, fat_per_100g: 0.1 },
  { name: '蘑菇', category: 'vegetable', kcal_per_100g: 20, carb_per_100g: 2.0, protein_per_100g: 3.1, fat_per_100g: 0.3 },
  { name: '藕', category: 'vegetable', kcal_per_100g: 73, carb_per_100g: 16.4, protein_per_100g: 1.9, fat_per_100g: 0.2 },
  { name: '南瓜', category: 'vegetable', kcal_per_100g: 22, carb_per_100g: 4.5, protein_per_100g: 0.7, fat_per_100g: 0.1 },

  // === 水果 (fruit) ===
  { name: '苹果', category: 'fruit', kcal_per_100g: 52, carb_per_100g: 13.8, protein_per_100g: 0.3, fat_per_100g: 0.2 },
  { name: '香蕉', category: 'fruit', kcal_per_100g: 89, carb_per_100g: 22.8, protein_per_100g: 1.1, fat_per_100g: 0.3 },
  { name: '橙子', category: 'fruit', kcal_per_100g: 47, carb_per_100g: 10.5, protein_per_100g: 0.9, fat_per_100g: 0.2 },
  { name: '葡萄', category: 'fruit', kcal_per_100g: 69, carb_per_100g: 17.2, protein_per_100g: 0.7, fat_per_100g: 0.2 },
  { name: '西瓜', category: 'fruit', kcal_per_100g: 30, carb_per_100g: 6.8, protein_per_100g: 0.6, fat_per_100g: 0.1 },
  { name: '猕猴桃', category: 'fruit', kcal_per_100g: 61, carb_per_100g: 14.5, protein_per_100g: 1.1, fat_per_100g: 0.5 },
  { name: '蓝莓', category: 'fruit', kcal_per_100g: 57, carb_per_100g: 14.1, protein_per_100g: 0.7, fat_per_100g: 0.3 },
  { name: '草莓', category: 'fruit', kcal_per_100g: 32, carb_per_100g: 7.1, protein_per_100g: 0.7, fat_per_100g: 0.3 },
  { name: '梨', category: 'fruit', kcal_per_100g: 51, carb_per_100g: 12.6, protein_per_100g: 0.4, fat_per_100g: 0.2 },
  { name: '芒果', category: 'fruit', kcal_per_100g: 60, carb_per_100g: 15.0, protein_per_100g: 0.8, fat_per_100g: 0.4 },
  { name: '柚子', category: 'fruit', kcal_per_100g: 38, carb_per_100g: 8.4, protein_per_100g: 0.7, fat_per_100g: 0.2 },
  { name: '桃子', category: 'fruit', kcal_per_100g: 42, carb_per_100g: 10.1, protein_per_100g: 0.9, fat_per_100g: 0.1 },
  { name: '火龙果', category: 'fruit', kcal_per_100g: 55, carb_per_100g: 13.0, protein_per_100g: 1.1, fat_per_100g: 0.4 },

  // === 奶制品 (dairy) ===
  { name: '全脂牛奶', category: 'dairy', kcal_per_100g: 61, carb_per_100g: 4.8, protein_per_100g: 3.2, fat_per_100g: 3.2 },
  { name: '低脂牛奶', category: 'dairy', kcal_per_100g: 43, carb_per_100g: 5.0, protein_per_100g: 3.5, fat_per_100g: 1.0 },
  { name: '酸奶(原味)', category: 'dairy', kcal_per_100g: 72, carb_per_100g: 11.0, protein_per_100g: 3.5, fat_per_100g: 1.5 },
  { name: '鸡蛋(煮)', category: 'dairy', kcal_per_100g: 144, carb_per_100g: 2.8, protein_per_100g: 13.3, fat_per_100g: 8.8 },
  { name: '鸡蛋(炒)', category: 'dairy', kcal_per_100g: 178, carb_per_100g: 3.2, protein_per_100g: 12.0, fat_per_100g: 13.0 },
  { name: '奶酪', category: 'dairy', kcal_per_100g: 350, carb_per_100g: 3.4, protein_per_100g: 25.0, fat_per_100g: 27.0 },
  { name: '豆浆', category: 'dairy', kcal_per_100g: 33, carb_per_100g: 1.2, protein_per_100g: 3.0, fat_per_100g: 1.6 },
  { name: '豆腐', category: 'dairy', kcal_per_100g: 76, carb_per_100g: 2.4, protein_per_100g: 8.1, fat_per_100g: 4.2 },

  // === 零食 (snack) ===
  { name: '薯片', category: 'snack', kcal_per_100g: 548, carb_per_100g: 49.0, protein_per_100g: 6.5, fat_per_100g: 37.0 },
  { name: '牛奶巧克力', category: 'snack', kcal_per_100g: 546, carb_per_100g: 57.0, protein_per_100g: 7.5, fat_per_100g: 32.0 },
  { name: '饼干', category: 'snack', kcal_per_100g: 433, carb_per_100g: 70.0, protein_per_100g: 8.0, fat_per_100g: 13.0 },
  { name: '蛋糕', category: 'snack', kcal_per_100g: 347, carb_per_100g: 47.0, protein_per_100g: 6.0, fat_per_100g: 15.0 },
  { name: '坚果(混合)', category: 'snack', kcal_per_100g: 607, carb_per_100g: 18.0, protein_per_100g: 18.0, fat_per_100g: 53.0 },
  { name: '花生', category: 'snack', kcal_per_100g: 567, carb_per_100g: 16.1, protein_per_100g: 25.8, fat_per_100g: 49.2 },
  { name: '杏仁', category: 'snack', kcal_per_100g: 579, carb_per_100g: 21.6, protein_per_100g: 21.2, fat_per_100g: 49.9 },
  { name: '牛肉干', category: 'snack', kcal_per_100g: 328, carb_per_100g: 11.0, protein_per_100g: 45.0, fat_per_100g: 11.5 },
  { name: '冰淇淋', category: 'snack', kcal_per_100g: 207, carb_per_100g: 24.0, protein_per_100g: 3.5, fat_per_100g: 11.0 },
  { name: '辣条', category: 'snack', kcal_per_100g: 420, carb_per_100g: 45.0, protein_per_100g: 8.0, fat_per_100g: 23.0 },

  // === 饮品 (beverage) ===
  { name: '可乐', category: 'beverage', kcal_per_100g: 42, carb_per_100g: 10.6, protein_per_100g: 0, fat_per_100g: 0 },
  { name: '雪碧', category: 'beverage', kcal_per_100g: 41, carb_per_100g: 10.2, protein_per_100g: 0, fat_per_100g: 0 },
  { name: '橙汁', category: 'beverage', kcal_per_100g: 45, carb_per_100g: 10.4, protein_per_100g: 0.7, fat_per_100g: 0.2 },
  { name: '苹果汁', category: 'beverage', kcal_per_100g: 46, carb_per_100g: 11.3, protein_per_100g: 0.1, fat_per_100g: 0.1 },
  { name: '美式咖啡(黑)', category: 'beverage', kcal_per_100g: 2, carb_per_100g: 0.3, protein_per_100g: 0.1, fat_per_100g: 0 },
  { name: '拿铁咖啡', category: 'beverage', kcal_per_100g: 58, carb_per_100g: 4.5, protein_per_100g: 2.8, fat_per_100g: 3.0 },
  { name: '奶茶(常规)', category: 'beverage', kcal_per_100g: 65, carb_per_100g: 10.0, protein_per_100g: 1.0, fat_per_100g: 2.5 },
  { name: '啤酒', category: 'beverage', kcal_per_100g: 43, carb_per_100g: 3.6, protein_per_100g: 0.5, fat_per_100g: 0 },
  { name: '白酒', category: 'beverage', kcal_per_100g: 298, carb_per_100g: 0.5, protein_per_100g: 0, fat_per_100g: 0 },
  { name: '运动饮料', category: 'beverage', kcal_per_100g: 26, carb_per_100g: 6.4, protein_per_100g: 0, fat_per_100g: 0 },

  // === 其他 (other) ===
  { name: '食用油', category: 'other', kcal_per_100g: 899, carb_per_100g: 0, protein_per_100g: 0, fat_per_100g: 99.9 },
  { name: '橄榄油', category: 'other', kcal_per_100g: 884, carb_per_100g: 0, protein_per_100g: 0, fat_per_100g: 100 },
  { name: '白砂糖', category: 'other', kcal_per_100g: 400, carb_per_100g: 99.9, protein_per_100g: 0, fat_per_100g: 0 },
  { name: '蜂蜜', category: 'other', kcal_per_100g: 304, carb_per_100g: 80.3, protein_per_100g: 0.3, fat_per_100g: 0 },
  { name: '酱油', category: 'other', kcal_per_100g: 53, carb_per_100g: 5.6, protein_per_100g: 8.0, fat_per_100g: 0.1 },
  { name: '醋', category: 'other', kcal_per_100g: 21, carb_per_100g: 4.9, protein_per_100g: 0.4, fat_per_100g: 0 },
  { name: '番茄酱', category: 'other', kcal_per_100g: 81, carb_per_100g: 19.0, protein_per_100g: 1.7, fat_per_100g: 0.2 },
  { name: '沙拉酱', category: 'other', kcal_per_100g: 475, carb_per_100g: 10.0, protein_per_100g: 1.0, fat_per_100g: 48.0 },
  { name: '辣椒油', category: 'other', kcal_per_100g: 885, carb_per_100g: 1.5, protein_per_100g: 0.5, fat_per_100g: 98.0 },
  { name: '老干妈', category: 'other', kcal_per_100g: 520, carb_per_100g: 12.0, protein_per_100g: 5.0, fat_per_100g: 51.0 },
  { name: '芝麻酱', category: 'other', kcal_per_100g: 618, carb_per_100g: 10.0, protein_per_100g: 19.0, fat_per_100g: 58.0 }
]

function getFoodLibrary() {
  try {
    const data = wx.getStorageSync('food_library')
    if (data && data.length > 0) return JSON.parse(data)
  } catch (e) {
    // 数据损坏，重新初始化
  }
  return null
}

function initFoodLibrary() {
  const existing = getFoodLibrary()
  if (existing) return existing

  const foods = PRESET_FOODS.map(f => ({
    ...f,
    id: generateId()
  }))
  wx.setStorageSync('food_library', JSON.stringify(foods))
  return foods
}

module.exports = {
  PRESET_FOODS,
  getFoodLibrary,
  initFoodLibrary
}
