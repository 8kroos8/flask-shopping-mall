"""
insights.py — AI 销售洞察助手 (规则引擎)
=========================================
功能: 基于数据库实时统计生成 5 类经营建议,零外部依赖

规则:
  1. 库存预警   — 分类库存 < 近30天销量×0.5  → 建议补货
  2. 滞销品检测  — 上架>90天 + 销量<3 + 有库存 → 建议降价
  3. 爆款排行榜  — 销量 Top 3                    → 建议置顶
  4. 待审批堆积  — pending ≥ 5 笔                → 提醒处理
  5. 营收环比    — 本月 vs 上月 >10% 变动          → 趋势预警

输出: 最多 6 条 {type, icon, text} 结构
关联: views/dashboard.py (index 路由), templates/dashboard.html (洞察面板)
"""

from datetime import datetime, timedelta
from sqlalchemy import func
from models import Furniture, Order, OrderItem, db


def generate_insights():
    suggestions = []

    # --- 1. 库存预警：分类级别 ---
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    cat_sales = db.session.query(
        Furniture.category,
        func.coalesce(func.sum(OrderItem.quantity), 0)
    ).join(OrderItem, OrderItem.product_id == Furniture.id)\
     .join(Order, Order.id == OrderItem.order_id)\
     .filter(Order.created_at >= thirty_days_ago)\
     .filter(Order.status.in_(['approved', 'shipped', 'delivered']))\
     .group_by(Furniture.category).all()
    cat_sales_map = {c: float(s) for c, s in cat_sales}

    cat_stock = db.session.query(
        Furniture.category,
        func.sum(Furniture.stock)
    ).group_by(Furniture.category).all()

    for cat, stock in cat_stock:
        stock = float(stock)
        monthly = cat_sales_map.get(cat, 0)
        if monthly > 0 and stock < monthly * 0.5:
            suggestions.append({
                'type': 'warning',
                'icon': 'exclamation-triangle',
                'text': f'{cat}类库存仅剩 {int(stock)} 件，近30天销量 {int(monthly)} 件，建议尽快补货'
            })
        elif stock == 0:
            suggestions.append({
                'type': 'danger',
                'icon': 'times-circle',
                'text': f'{cat}类全部售罄，库存为 0，请紧急补货'
            })

    # --- 2. 滞销品检测 ---
    ninety_days_ago = datetime.utcnow() - timedelta(days=90)
    slow_movers = Furniture.query.filter(
        Furniture.created_at <= ninety_days_ago,
        Furniture.sales_count < 3,
        Furniture.stock > 0
    ).order_by(Furniture.sales_count.asc()).limit(3).all()

    for p in slow_movers:
        days = (datetime.utcnow() - p.created_at).days
        suggestions.append({
            'type': 'info',
            'icon': 'chart-line',
            'text': f'「{p.name}」上架 {days} 天仅售 {p.sales_count} 件（库存 {p.stock}），建议降价促销'
        })

    # --- 3. 爆款排行 ---
    top_sellers = Furniture.query.filter(Furniture.sales_count > 0)\
        .order_by(Furniture.sales_count.desc()).limit(3).all()

    medals = ['[金]', '[银]', '[铜]']
    for i, p in enumerate(top_sellers):
        prefix = medals[i] if i < 3 else '*'
        suggestions.append({
            'type': 'success',
            'icon': 'fire',
            'text': f'{prefix} 「{p.name}」为本店销量冠军，已售 {p.sales_count} 件，建议首页置顶'
        })

    # --- 4. 待审批堆积 ---
    pending_count = Order.query.filter_by(status='pending').count()
    if pending_count >= 5:
        suggestions.append({
            'type': 'warning',
            'icon': 'clock',
            'text': f'当前有 {pending_count} 笔订单等待审批，建议尽快处理'
        })

    # --- 5. 营收趋势对比 ---
    this_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)
    last_month_end = this_month_start - timedelta(seconds=1)

    this_month_rev = float(db.session.query(func.coalesce(func.sum(Order.total_price), 0))\
        .filter(Order.created_at >= this_month_start)\
        .filter(Order.status.in_(['approved', 'shipped', 'delivered'])).scalar() or 0)

    last_month_rev = float(db.session.query(func.coalesce(func.sum(Order.total_price), 0))\
        .filter(Order.created_at >= last_month_start)\
        .filter(Order.created_at <= last_month_end)\
        .filter(Order.status.in_(['approved', 'shipped', 'delivered'])).scalar() or 0)

    if last_month_rev > 0 and this_month_rev > 0:
        change = (this_month_rev - last_month_rev) / last_month_rev * 100
        if abs(change) > 10:
            direction = '增长' if change > 0 else '下降'
            s_type = 'success' if change > 0 else 'danger'
            suggestions.append({
                'type': s_type,
                'icon': 'arrow-up' if change > 0 else 'arrow-down',
                'text': f'本月营收 ¥{this_month_rev:.0f}，环比上月{direction} {abs(change):.0f}%'
            })
    elif this_month_rev == 0 and last_month_rev > 0:
        suggestions.append({
            'type': 'warning',
            'icon': 'exclamation-circle',
            'text': '本月尚无有效营收，请检查订单审批是否及时'
        })

    return suggestions[:6]
