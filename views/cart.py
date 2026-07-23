"""
views/cart.py — 购物车与订单蓝图 (cart_page)
=============================================
蓝图前缀: /
主要路由:
  GET  /cart                 — 购物车页
  POST /cart/add             — 加入购物车
  POST /cart/update/<id>     — 更新数量
  POST /cart/remove/<id>     — 移除商品
  GET  /checkout             — 结算页
  POST /order/create         — 创建订单 (清空购物车)
  GET  /orders               — 我的订单列表

辅助: get_current_user() — 从 cookie (user_id/name) 获取当前用户 ORM 记录

关联: models.py (CartItem/Order/OrderItem/Furniture/User), templates/
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from models import Furniture, CartItem, Order, OrderItem, User, db

cart_page = Blueprint('cart_page', __name__)


def get_current_user():
    """从 cookie 获取当前用户 DB 记录"""
    user_id = request.cookies.get('user_id')
    if user_id and user_id != '0':
        return User.query.get(int(user_id))
    name = request.cookies.get('name')
    if name:
        return User.query.filter_by(name=name).first()
    return None


@cart_page.route('/cart')
def view_cart():
    user = get_current_user()
    if not user:
        return redirect(url_for('index_page.index'))

    cart_items = CartItem.query.filter_by(user_id=user.id).all()
    total_price = sum(item.product.price * item.quantity for item in cart_items if item.product)
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)


@cart_page.route('/cart/add', methods=['POST'])
def add_to_cart():
    user = get_current_user()
    if not user:
        return jsonify({'code': 0, 'msg': '请先登录'})

    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', 1, type=int)

    if not product_id or quantity < 1:
        return jsonify({'code': 0, 'msg': '参数错误'})

    product = Furniture.query.get(product_id)
    if not product:
        return jsonify({'code': 0, 'msg': '商品不存在'})

    if quantity > product.stock:
        return jsonify({'code': 0, 'msg': '库存不足'})

    cart_item = CartItem.query.filter_by(user_id=user.id, product_id=product_id).first()
    if cart_item:
        if cart_item.quantity + quantity > product.stock:
            return jsonify({'code': 0, 'msg': '超出库存数量'})
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(user_id=user.id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)

    db.session.commit()

    cart_count = CartItem.query.filter_by(user_id=user.id).count()
    return jsonify({'code': 1, 'msg': '已加入购物车', 'cart_count': cart_count})


@cart_page.route('/cart/update/<int:item_id>', methods=['POST'])
def update_cart(item_id):
    user = get_current_user()
    if not user:
        return jsonify({'code': 0, 'msg': '请先登录'})

    quantity = request.form.get('quantity', type=int)
    if not quantity or quantity < 1:
        return jsonify({'code': 0, 'msg': '数量至少为1'})

    cart_item = CartItem.query.filter_by(id=item_id, user_id=user.id).first()
    if not cart_item:
        return jsonify({'code': 0, 'msg': '购物车项不存在'})

    if quantity > cart_item.product.stock:
        return jsonify({'code': 0, 'msg': '超出库存数量'})

    cart_item.quantity = quantity
    db.session.commit()

    total_price = sum(
        item.product.price * item.quantity
        for item in CartItem.query.filter_by(user_id=user.id).all()
        if item.product
    )
    item_total = cart_item.product.price * cart_item.quantity
    return jsonify({'code': 1, 'msg': '更新成功', 'total_price': round(total_price, 2),
                    'item_total': round(item_total, 2)})


@cart_page.route('/cart/remove/<int:item_id>', methods=['POST'])
def remove_from_cart(item_id):
    user = get_current_user()
    if not user:
        return jsonify({'code': 0, 'msg': '请先登录'})

    cart_item = CartItem.query.filter_by(id=item_id, user_id=user.id).first()
    if not cart_item:
        return jsonify({'code': 0, 'msg': '购物车项不存在'})

    db.session.delete(cart_item)
    db.session.commit()

    remaining_items = CartItem.query.filter_by(user_id=user.id).all()
    total_price = sum(item.product.price * item.quantity for item in remaining_items if item.product)
    cart_count = len(remaining_items)
    return jsonify({'code': 1, 'msg': '已移除', 'total_price': round(total_price, 2), 'cart_count': cart_count})


@cart_page.route('/checkout')
def checkout():
    user = get_current_user()
    if not user:
        return redirect(url_for('index_page.index'))

    cart_items = CartItem.query.filter_by(user_id=user.id).all()
    if not cart_items:
        return redirect(url_for('cart_page.view_cart'))

    total_price = sum(item.product.price * item.quantity for item in cart_items if item.product)
    return render_template('checkout.html', cart_items=cart_items, total_price=total_price, user=user)


@cart_page.route('/order/create', methods=['POST'])
def create_order():
    user = get_current_user()
    if not user:
        return jsonify({'code': 0, 'msg': '请先登录'})

    receiver_name = request.form.get('receiver_name', '').strip()
    receiver_phone = request.form.get('receiver_phone', '').strip()
    receiver_address = request.form.get('receiver_address', '').strip()

    if not receiver_name or not receiver_phone or not receiver_address:
        return jsonify({'code': 0, 'msg': '请填写完整的收货信息'})

    cart_items = CartItem.query.filter_by(user_id=user.id).all()
    if not cart_items:
        return jsonify({'code': 0, 'msg': '购物车为空'})

    total_price = sum(item.product.price * item.quantity for item in cart_items if item.product)

    order = Order(
        user_id=user.id,
        total_price=total_price,
        status='pending',
        receiver_name=receiver_name,
        receiver_phone=receiver_phone,
        receiver_address=receiver_address
    )
    db.session.add(order)
    db.session.flush()

    for cart_item in cart_items:
        product = cart_item.product
        if product:
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_image=product.image,
                quantity=cart_item.quantity,
                price=product.price
            )
            db.session.add(order_item)
        db.session.delete(cart_item)

    db.session.commit()
    return jsonify({'code': 1, 'msg': '下单成功，等待管理员审批', 'order_id': order.id})


@cart_page.route('/orders')
def order_list():
    user = get_current_user()
    if not user:
        return redirect(url_for('index_page.index'))

    orders = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)
