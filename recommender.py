"""
recommender.py — 智能推荐引擎
==============================
功能: 基于商品属性和用户行为生成个性化推荐

函数:
  recommend_for_product(product, limit=4)
    → 单品推荐: 综合 同分类/同风格/同品牌/价格/销量/评分 加权排序
  recommend_for_user(user_id, limit=4)
    → 个性化推荐: 基于用户购买历史分析偏好,冷启动降级为热销排行

评分权重: 分类(30-35) > 风格(20) > 品牌(15) > 价格(15) > 销量(10-15) > 评分(10)
依赖: models.Furniture, Order, OrderItem, Review
关联: views/home.py (product_detail, index)
"""

from collections import Counter
from models import Furniture, OrderItem, Order, Review, db


def recommend_for_product(product, limit=4):
    """基于商品属性推荐相似商品（同分类 > 同风格 > 同品牌 > 价格接近 > 销量 > 评分）"""
    candidates = Furniture.query.filter(Furniture.id != product.id).all()
    if not candidates:
        return []

    prices = [p.price for p in candidates] + [product.price]
    min_p, max_p = min(prices), max(prices)
    max_sales = max(p.sales_count for p in candidates) or 1

    scored = []
    for c in candidates:
        score = 0
        if c.category == product.category:
            score += 30
        if c.style == product.style:
            score += 20
        if c.brand == product.brand:
            score += 15

        price_range = max(max_p - min_p, 1)
        price_diff = abs(product.price - c.price)
        score += 15 * (1 - price_diff / price_range)

        score += 10 * (c.sales_count / max_sales)
        score += 10 * (c.rating / 5.0)

        scored.append((c, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return [item[0] for item in scored[:limit]]


def recommend_for_user(user_id, limit=4):
    """基于用户购买+评分历史做个性化推荐，冷启动降级为热销排行"""
    # 获取用户购买过的商品分类、风格、品牌、价格
    purchased = db.session.query(Furniture.category, Furniture.style, Furniture.brand, Furniture.price)\
        .join(OrderItem, OrderItem.product_id == Furniture.id)\
        .join(Order, Order.id == OrderItem.order_id)\
        .filter(Order.user_id == user_id)\
        .all()

    # 收集已评分和已购买的商品 ID 用于排除
    rated_ids = [r.product_id for r in Review.query.filter_by(user_id=user_id).all()]
    purchased_ids = [oi.product_id for oi in OrderItem.query.join(Order)
                     .filter(Order.user_id == user_id).all()]
    exclude_ids = set(purchased_ids + rated_ids)

    # 冷启动：无购买记录时降级为热销排行
    if not purchased:
        return Furniture.query.order_by(Furniture.sales_count.desc()).limit(limit).all()

    cat_counter = Counter(p[0] for p in purchased)
    style_counter = Counter(p[1] for p in purchased)
    brand_counter = Counter(p[2] for p in purchased)
    user_prices = [p[3] for p in purchased]
    avg_price = sum(user_prices) / len(user_prices)

    top_cat = cat_counter.most_common(1)[0][0]
    top_style = style_counter.most_common(1)[0][0] if style_counter else ''
    top_brand = brand_counter.most_common(1)[0][0] if brand_counter else ''

    # 候选商品：排除已购买/已评分
    if exclude_ids:
        candidates = Furniture.query.filter(~Furniture.id.in_(exclude_ids)).all()
    else:
        candidates = Furniture.query.order_by(Furniture.sales_count.desc()).limit(limit * 3).all()

    if not candidates:
        return Furniture.query.order_by(Furniture.sales_count.desc()).limit(limit).all()

    prices = [p.price for p in candidates] + [avg_price]
    min_p, max_p = min(prices), max(prices)
    max_sales = max(p.sales_count for p in candidates) or 1

    scored = []
    for c in candidates:
        score = 0
        if c.category == top_cat:
            score += 35
        if c.style == top_style:
            score += 20
        if c.brand == top_brand:
            score += 15

        price_range = max(max_p - min_p, 1)
        price_diff = abs(avg_price - c.price)
        score += 15 * (1 - price_diff / price_range)

        score += 15 * (c.sales_count / max_sales)

        scored.append((c, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return [item[0] for item in scored[:limit]]
