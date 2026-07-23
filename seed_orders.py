"""
seed_orders.py — 模拟订单数据生成器
====================================
功能: 清空旧订单并插入 20 条模拟订单,覆盖 5 种状态,时间跨度近 6 个月
状态: pending(3) / approved(3) / rejected(2) / shipped(4) / delivered(8)
用户: test / demo

注意: 运行前确保已通过 init_db.py 初始化商品和用户数据
关联: app.py, models.py
用法: python seed_orders.py
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from models import db, Order, OrderItem, User, Furniture
from datetime import datetime, timedelta
import random

random.seed(42)
STATUSES = ['pending', 'approved', 'rejected', 'shipped', 'delivered']

MOCK_ORDERS = [
    # (days_ago, status, user_name, items: [(product_id, qty)], notes, reject_reason)
    (3,   'pending',   'test',  [(1,1)], '', ''),
    (5,   'pending',   'demo',  [(2,2),(9,1)], '', ''),
    (7,   'pending',   'test',  [(5,1)], '', ''),
    (15,  'approved',  'test',  [(3,1)], '品质不错，照常发货', ''),
    (20,  'approved',  'demo',  [(4,1),(7,1)], '已电话确认', ''),
    (28,  'approved',  'test',  [(6,1),(10,2)], '', ''),
    (40,  'rejected',  'demo',  [(8,1)], '', '该商品已停产，请联系用户换购'),
    (50,  'rejected',  'test',  [(2,1),(11,1)], '', '收货地址超出配送范围'),
    (60,  'shipped',   'test',  [(9,2),(14,1)], '顺丰快递', ''),
    (75,  'shipped',   'demo',  [(1,1),(12,1),(18,3)], '已发京东物流', ''),
    (90,  'shipped',   'test',  [(13,1)], '', ''),
    (100, 'delivered', 'test',  [(15,2),(20,1)], '客户已签收', ''),
    (110, 'delivered', 'demo',  [(3,1),(16,2)], '', ''),
    (120, 'delivered', 'test',  [(4,2)], '', ''),
    (130, 'delivered', 'demo',  [(5,1),(17,3)], '好评返现已发', ''),
    (140, 'shipped',   'test',  [(6,1),(19,1)], '', ''),
    (145, 'delivered', 'demo',  [(7,1),(8,1),(10,1)], '', ''),
    (150, 'delivered', 'test',  [(11,2),(13,1)], '', ''),
    (155, 'shipped',   'demo',  [(2,1),(14,2)], '圆通快递', ''),
    (160, 'delivered', 'test',  [(12,1),(16,1)], '门卫代收', ''),
]

RECEIVERS = [
    {'name': '张三', 'phone': '13800000001', 'address': '北京市海淀区中关村南大街10号'},
    {'name': '李四', 'phone': '13900000002', 'address': '上海市徐汇区漕溪北路888号'},
    {'name': '王五', 'phone': '13700000003', 'address': '广州市天河区体育西路100号'},
    {'name': '赵六', 'phone': '13600000004', 'address': '深圳市南山区科技园南区8栋'},
    {'name': '孙七', 'phone': '13500000005', 'address': '杭州市西湖区文三路555号'},
    {'name': '周八', 'phone': '13400000006', 'address': '成都市武侯区天府大道中段66号'},
]


def insert_mock_orders():
    with app.app_context():
        users = {u.name: u for u in User.query.all()}
        furniture_list = {f.id: f for f in Furniture.query.all()}

        # 清空已有订单
        OrderItem.query.delete()
        Order.query.delete()
        db.session.commit()

        for i, (days_ago, status, uname, items, notes, reject_reason) in enumerate(MOCK_ORDERS):
            user = users.get(uname)
            if not user:
                continue

            created = datetime.utcnow() - timedelta(days=days_ago)
            total = sum(furniture_list[pid].price * qty for pid, qty in items)

            order = Order(
                user_id=user.id,
                total_price=round(total, 2),
                status=status,
                receiver_name=RECEIVERS[i % len(RECEIVERS)]['name'],
                receiver_phone=RECEIVERS[i % len(RECEIVERS)]['phone'],
                receiver_address=RECEIVERS[i % len(RECEIVERS)]['address'],
                created_at=created
            )

            if notes:
                order.notes = notes
            if reject_reason:
                order.reject_reason = reject_reason

            if status in ('approved', 'rejected', 'shipped', 'delivered'):
                order.reviewed_at = created + timedelta(hours=random.randint(1, 24))

            if status in ('shipped', 'delivered'):
                order.shipped_at = order.reviewed_at + timedelta(hours=random.randint(4, 48))

            if status == 'delivered':
                order.delivered_at = order.shipped_at + timedelta(days=random.randint(1, 5))

            db.session.add(order)
            db.session.flush()

            for pid, qty in items:
                prod = furniture_list[pid]
                oi = OrderItem(
                    order_id=order.id,
                    product_id=pid,
                    product_name=prod.name,
                    product_image=prod.image,
                    quantity=qty,
                    price=prod.price
                )
                db.session.add(oi)

                # 扣减已审批/发货/签收订单的库存
                if status in ('approved', 'shipped', 'delivered'):
                    prod.stock = max(0, prod.stock - qty)
                    prod.sales_count += qty

        db.session.commit()

        # 统计
        for s in STATUSES:
            cnt = Order.query.filter_by(status=s).count()
            print(f'  {s}: {cnt} 单')

        total = Order.query.count()
        revenue = sum(o.total_price for o in Order.query.filter(Order.status.in_(['approved','shipped','delivered'])).all())
        print(f'\n共 {total} 条模拟订单，有效营收 ¥{revenue:.2f}')


if __name__ == '__main__':
    insert_mock_orders()
