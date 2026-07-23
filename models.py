"""
models.py — 数据模型层 (ORM)
============================
功能: 定义全部 6 个数据表对应的 SQLAlchemy 模型

模型清单:
  Furniture  — 家具商品表 (名称 / 分类 / 品牌 / 价格 / 库存 / 评分...)
  User       — 用户表 (用户名 / 密码 / 邮箱 / 电话 / 地址)
  CartItem   — 购物车表 (FK→user, FK→furniture)
  Order      — 订单表 (FK→user, 状态流转: pending→approved→shipped→delivered)
  OrderItem  — 订单明细表 (FK→order, FK→furniture, 商品快照)
  Review     — 评分表 (FK→user, FK→furniture, UNIQUE(user_id,product_id))

关联: settings.db, 对应 db_mysql.sql 建表语句
"""

from settings import db
from datetime import datetime


class Furniture(db.Model):
    __tablename__ = 'furniture'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    category = db.Column(db.String(50))
    brand = db.Column(db.String(100))
    material = db.Column(db.String(100))
    color = db.Column(db.String(50))
    style = db.Column(db.String(50))
    price = db.Column(db.Float)
    original_price = db.Column(db.Float)
    description = db.Column(db.TEXT)
    image = db.Column(db.String(200))
    stock = db.Column(db.Integer, default=0)
    sales_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=5.0)
    is_featured = db.Column(db.Boolean, default=False)
    is_new = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'brand': self.brand,
            'material': self.material,
            'color': self.color,
            'style': self.style,
            'price': self.price,
            'original_price': self.original_price,
            'description': self.description,
            'image': self.image,
            'stock': self.stock,
            'sales_count': self.sales_count,
            'rating': self.rating,
            'is_featured': self.is_featured,
            'is_new': self.is_new
        }

    def __repr__(self):
        return 'Furniture: %s, %s' % (self.name, self.id)


class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return 'User: %s, %s' % (self.name, self.id)


class CartItem(db.Model):
    __tablename__ = 'cart_item'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('furniture.id'))
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Furniture', backref='cart_items')

    def __repr__(self):
        return 'CartItem: user=%s, product=%s' % (self.user_id, self.product_id)


class Order(db.Model):
    __tablename__ = 'order'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    total_price = db.Column(db.Float)
    status = db.Column(db.String(20), default='pending')  # pending/approved/rejected/shipped/delivered
    receiver_name = db.Column(db.String(100))
    receiver_phone = db.Column(db.String(20))
    receiver_address = db.Column(db.String(250))
    notes = db.Column(db.String(500), default='')          # 管理员备注
    reject_reason = db.Column(db.String(500), default='')   # 拒绝原因
    reviewed_at = db.Column(db.DateTime)                    # 审批时间
    shipped_at = db.Column(db.DateTime)                     # 发货时间
    delivered_at = db.Column(db.DateTime)                   # 签收时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='orders')
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else '',
            'total_price': round(self.total_price, 2) if self.total_price else 0,
            'status': self.status,
            'receiver_name': self.receiver_name or '',
            'receiver_phone': self.receiver_phone or '',
            'receiver_address': self.receiver_address or '',
            'notes': self.notes or '',
            'reject_reason': self.reject_reason or '',
            'reviewed_at': self.reviewed_at.strftime('%Y-%m-%d %H:%M') if self.reviewed_at else '',
            'shipped_at': self.shipped_at.strftime('%Y-%m-%d %H:%M') if self.shipped_at else '',
            'delivered_at': self.delivered_at.strftime('%Y-%m-%d %H:%M') if self.delivered_at else '',
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
            'items': [{
                'product_name': item.product_name,
                'product_image': item.product_image,
                'product_id': item.product_id,
                'quantity': item.quantity,
                'price': item.price,
                'subtotal': round(item.price * item.quantity, 2)
            } for item in self.items]
        }

    def __repr__(self):
        return 'Order: %s, %s' % (self.id, self.status)


class OrderItem(db.Model):
    __tablename__ = 'order_item'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('furniture.id'))
    product_name = db.Column(db.String(200))
    product_image = db.Column(db.String(200))
    quantity = db.Column(db.Integer)
    price = db.Column(db.Float)

    def __repr__(self):
        return 'OrderItem: order=%s, product=%s' % (self.order_id, self.product_name)


class Review(db.Model):
    __tablename__ = 'review'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('furniture.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'product_id'),)

    def __repr__(self):
        return 'Review: user=%s, product=%s, score=%s' % (self.user_id, self.product_id, self.score)
