"""
views/dashboard.py — 后台管理蓝图 (dashboard_bp)
================================================
蓝图前缀: /dashboard  |  权限: @admin_required (session['is_admin'])

主要路由:
  # 管理端登录
  GET|POST /login                          — 后台登录页
  GET      /logout                         — 退出后台

  # 仪表盘
  GET  /                                   — 数据可视化面板 (6 图表 + 5 KPI + AI 洞察)

  # 用户管理 CRUD
  GET  /users                              — 用户管理页
  GET  /api/users                          — 用户列表 API
  POST /api/users/create                   — 创建用户
  PUT  /api/users/<id>                     — 更新用户
  DELETE /api/users/<id>                   — 删除用户

  # 商品管理 CRUD
  GET  /products                           — 商品管理页
  GET  /api/products                       — 商品列表 API
  POST /api/products/create                — 创建商品 (含图片上传)
  PUT  /api/products/<id>                  — 更新商品
  DELETE /api/products/<id>                — 删除商品

  # 订单管理
  GET  /orders                             — 订单管理页
  GET  /api/orders                         — 订单列表 (搜索/筛选/分页)
  POST /api/orders/<id>/approve            — 审批通过 (扣库存+加销量)
  POST /api/orders/<id>/reject             — 拒绝
  POST /api/orders/<id>/ship               — 发货
  POST /api/orders/create                  — 管理员直接创建订单
  DELETE /api/orders/<id>                  — 删除订单
  GET  /api/orders/stats                   — 订单统计 API

关联: insights.py (AI 洞察), models.py, templates/admin_*.html, templates/dashboard.html
"""

import os
import uuid
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, current_app
from models import Furniture, Order, OrderItem, User, db
from datetime import datetime, timedelta
from sqlalchemy import func, case
from insights import generate_insights

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

ADMIN_USERNAME = 'kroos'
ADMIN_PASSWORD = '123456'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def _month_label(col):
    """返回兼容 MySQL 和 SQLite 的年月格式化表达式"""
    try:
        engine = db.engine
        if engine and engine.dialect.name == 'sqlite':
            return func.strftime('%Y-%m', col)
    except Exception:
        pass
    return func.date_format(col, '%Y-%m')
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'img')


def admin_required(f):
    """装饰器：要求管理员登录"""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('dashboard.admin_login'))
        return f(*args, **kwargs)
    return decorated


def rows_to_list(rows):
    return [[item for item in row] for row in rows]


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── 管理员登录/登出 ───

@dashboard_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            return jsonify({'code': 1, 'msg': '登录成功', 'redirect': url_for('dashboard.index')})
        return jsonify({'code': 0, 'msg': '用户名或密码错误'})
    return render_template('admin_login.html')


@dashboard_bp.route('/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('dashboard.admin_login'))


# ─── 仪表盘（仅管理员） ───

@dashboard_bp.route('/')
@admin_required
def index():
    total_products = Furniture.query.count()
    total_users = User.query.count()
    total_orders = Order.query.count()
    pending_count = Order.query.filter_by(status='pending').count()
    total_revenue = db.session.query(func.coalesce(func.sum(Order.total_price), 0)) \
                              .filter(Order.status.in_(['approved', 'shipped', 'delivered'])).scalar() or 0

    category_data = rows_to_list(
        db.session.query(Furniture.category, func.count(Furniture.id))
        .group_by(Furniture.category).all()
    )
    brand_sales = rows_to_list(
        db.session.query(Furniture.brand, func.sum(Furniture.sales_count))
        .group_by(Furniture.brand).order_by(func.sum(Furniture.sales_count).desc()).limit(5).all()
    )
    price_distribution = rows_to_list(
        db.session.query(
            case(
                (Furniture.price < 1000, '0-1000'),
                (Furniture.price < 2000, '1000-2000'),
                (Furniture.price < 3000, '2000-3000'),
                (Furniture.price < 5000, '3000-5000'),
                else_='5000+'
            ).label('range'),
            func.count(Furniture.id)
        ).group_by('range').order_by('range').all()
    )

    # 订单状态分布
    order_status_data = rows_to_list(
        db.session.query(Order.status, func.count(Order.id))
        .group_by(Order.status).all()
    )
    # 按月营收（近6个月）
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly_revenue = rows_to_list(
        db.session.query(
            _month_label(Order.created_at).label('month'),
            func.coalesce(func.sum(Order.total_price), 0)
        ).filter(Order.created_at >= six_months_ago)
         .filter(Order.status.in_(['approved', 'shipped', 'delivered']))
         .group_by('month').order_by('month').all()
    )

    # 各分类有效营收
    cat_revenue = rows_to_list(
        db.session.query(
            Furniture.category,
            func.coalesce(func.sum(OrderItem.price * OrderItem.quantity), 0)
        ).join(OrderItem, OrderItem.product_id == Furniture.id)
         .join(Order, Order.id == OrderItem.order_id)
         .filter(Order.status.in_(['approved', 'shipped', 'delivered']))
         .group_by(Furniture.category)
         .order_by(func.sum(OrderItem.price * OrderItem.quantity).desc()).all()
    )

    return render_template('dashboard.html',
                           total_products=total_products,
                           total_users=total_users,
                           total_orders=total_orders,
                           pending_count=pending_count,
                           total_revenue=round(float(total_revenue), 2),
                           category_data=category_data,
                           brand_sales=brand_sales,
                           price_distribution=price_distribution,
                           order_status_data=order_status_data,
                           monthly_revenue=monthly_revenue,
                           cat_revenue=cat_revenue,
                           insights=generate_insights())


# ─── 用户管理 CRUD（仅管理员） ───

@dashboard_bp.route('/users')
@admin_required
def users_page():
    return render_template('admin_users.html')


@dashboard_bp.route('/api/users')
@admin_required
def api_users_list():
    users = User.query.order_by(User.id.desc()).all()
    return jsonify({'code': 1, 'data': [{
        'id': u.id, 'name': u.name, 'email': u.email or '',
        'phone': u.phone or '', 'address': u.address or '',
        'created_at': u.created_at.strftime('%Y-%m-%d %H:%M') if u.created_at else ''
    } for u in users]})


@dashboard_bp.route('/api/users/create', methods=['POST'])
@admin_required
def api_user_create():
    name = request.form.get('name', '').strip()
    password = request.form.get('password', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    address = request.form.get('address', '').strip()

    if not name or len(name) < 2:
        return jsonify({'code': 0, 'msg': '用户名至少2位'})
    if not password or len(password) < 6:
        return jsonify({'code': 0, 'msg': '密码至少6位'})
    if User.query.filter_by(name=name).first():
        return jsonify({'code': 0, 'msg': '用户名已存在'})

    user = User(name=name, password=password, email=email, phone=phone, address=address)
    db.session.add(user)
    db.session.commit()
    return jsonify({'code': 1, 'msg': '创建成功'})


@dashboard_bp.route('/api/users/<int:user_id>', methods=['PUT'])
@admin_required
def api_user_update(user_id):
    user = User.query.get_or_404(user_id)
    name = request.form.get('name', '').strip()
    password = request.form.get('password', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    address = request.form.get('address', '').strip()

    if name and name != user.name:
        if User.query.filter_by(name=name).first():
            return jsonify({'code': 0, 'msg': '用户名已存在'})
        if len(name) < 2:
            return jsonify({'code': 0, 'msg': '用户名至少2位'})
        user.name = name
    if password:
        if len(password) < 6:
            return jsonify({'code': 0, 'msg': '密码至少6位'})
        user.password = password
    if email:
        user.email = email
    if phone:
        user.phone = phone
    if address:
        user.address = address

    db.session.commit()
    return jsonify({'code': 1, 'msg': '更新成功'})


@dashboard_bp.route('/api/users/<int:user_id>', methods=['DELETE'])
@admin_required
def api_user_delete(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 1, 'msg': '删除成功'})


# ─── 商品管理 CRUD（仅管理员） ───

@dashboard_bp.route('/products')
@admin_required
def products_page():
    return render_template('admin_products.html')


@dashboard_bp.route('/api/products')
@admin_required
def api_products_list():
    products = Furniture.query.order_by(Furniture.id.desc()).all()
    return jsonify({'code': 1, 'data': [p.to_dict() for p in products]})


@dashboard_bp.route('/api/products/create', methods=['POST'])
@admin_required
def api_product_create():
    name = request.form.get('name', '').strip()
    category = request.form.get('category', '').strip()
    brand = request.form.get('brand', '').strip()
    material = request.form.get('material', '').strip()
    color = request.form.get('color', '').strip()
    style = request.form.get('style', '').strip()
    price = request.form.get('price', type=float)
    original_price = request.form.get('original_price', type=float)
    description = request.form.get('description', '').strip()
    stock = request.form.get('stock', 0, type=int)
    is_featured = request.form.get('is_featured') == '1'
    is_new = request.form.get('is_new') == '1'

    if not name or not category:
        return jsonify({'code': 0, 'msg': '名称和分类为必填项'})

    # 图片上传
    image_filename = 'furniture.png'  # 默认初始图片
    if 'image' in request.files:
        file = request.files['image']
        if file.filename and allowed_file(file.filename):
            file.seek(0, 2)
            size = file.tell()
            file.seek(0)
            if size > MAX_FILE_SIZE:
                return jsonify({'code': 0, 'msg': '图片大小不能超过5MB'})
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_filename = f'product_{uuid.uuid4().hex[:8]}.{ext}'
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            file.save(os.path.join(UPLOAD_DIR, image_filename))

    product = Furniture(
        name=name, category=category, brand=brand,
        material=material, color=color, style=style,
        price=price or 0, original_price=original_price or price or 0,
        description=description, image=image_filename,
        stock=stock, is_featured=is_featured, is_new=is_new
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({'code': 1, 'msg': '创建成功'})


@dashboard_bp.route('/api/products/<int:product_id>', methods=['PUT'])
@admin_required
def api_product_update(product_id):
    product = Furniture.query.get_or_404(product_id)

    product.name = request.form.get('name', product.name).strip()
    product.category = request.form.get('category', product.category).strip()
    product.brand = request.form.get('brand', product.brand).strip()
    product.material = request.form.get('material', product.material).strip()
    product.color = request.form.get('color', product.color).strip()
    product.style = request.form.get('style', product.style).strip()
    if request.form.get('price'):
        product.price = float(request.form.get('price'))
    if request.form.get('original_price'):
        product.original_price = float(request.form.get('original_price'))
    product.description = request.form.get('description', product.description).strip()
    if request.form.get('stock'):
        product.stock = int(request.form.get('stock'))
    product.is_featured = request.form.get('is_featured') == '1'
    product.is_new = request.form.get('is_new') == '1'

    # 图片上传
    if 'image' in request.files:
        file = request.files['image']
        if file.filename and allowed_file(file.filename):
            file.seek(0, 2)
            size = file.tell()
            file.seek(0)
            if size > MAX_FILE_SIZE:
                return jsonify({'code': 0, 'msg': '图片大小不能超过5MB'})
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_filename = f'product_{uuid.uuid4().hex[:8]}.{ext}'
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            file.save(os.path.join(UPLOAD_DIR, image_filename))
            product.image = image_filename

    db.session.commit()
    return jsonify({'code': 1, 'msg': '更新成功'})


@dashboard_bp.route('/api/products/<int:product_id>', methods=['DELETE'])
@admin_required
def api_product_delete(product_id):
    product = Furniture.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'code': 1, 'msg': '删除成功'})


# ─── 订单管理页面（仅管理员） ───

@dashboard_bp.route('/orders')
@admin_required
def orders_page():
    users = User.query.order_by(User.name).all()
    users_json = [{'id': u.id, 'name': u.name, 'phone': u.phone or '', 'address': u.address or ''} for u in users]
    return render_template('admin_orders.html', users=users, users_json=users_json)


# ─── 订单 API：列表 & 搜索 ───

@dashboard_bp.route('/api/orders')
@admin_required
def api_orders_list():
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    user_id = request.args.get('user_id', '').strip()
    date_from = request.args.get('date_from', '').strip()
    date_to = request.args.get('date_to', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 15

    q = Order.query

    if keyword:
        try:
            q = q.filter(Order.id == int(keyword))
        except ValueError:
            q = q.filter(
                Order.receiver_name.contains(keyword) |
                Order.receiver_phone.contains(keyword)
            )
    if status:
        q = q.filter(Order.status == status)
    if user_id:
        q = q.filter(Order.user_id == int(user_id))
    if date_from:
        q = q.filter(Order.created_at >= datetime.strptime(date_from, '%Y-%m-%d'))
    if date_to:
        q = q.filter(Order.created_at <= datetime.strptime(date_to, '%Y-%m-%d') + timedelta(days=1))

    total = q.count()
    orders = q.order_by(Order.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        'code': 1,
        'data': [o.to_dict() for o in orders],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })


# ─── 订单 API：审批通过 ───

@dashboard_bp.route('/api/orders/<int:order_id>/approve', methods=['POST'])
@admin_required
def api_order_approve(order_id):
    order = Order.query.get_or_404(order_id)
    if order.status != 'pending':
        return jsonify({'code': 0, 'msg': '只能审批待处理的订单'})
    notes = request.form.get('notes', '').strip()
    order.status = 'approved'
    order.notes = notes
    order.reviewed_at = datetime.utcnow()

    # 扣减库存 + 增加销量
    for item in order.items:
        product = Furniture.query.get(item.product_id)
        if product and product.stock >= item.quantity:
            product.stock -= item.quantity
            product.sales_count += item.quantity

    db.session.commit()
    return jsonify({'code': 1, 'msg': '订单已审批通过'})


# ─── 订单 API：拒绝 ───

@dashboard_bp.route('/api/orders/<int:order_id>/reject', methods=['POST'])
@admin_required
def api_order_reject(order_id):
    order = Order.query.get_or_404(order_id)
    if order.status != 'pending':
        return jsonify({'code': 0, 'msg': '只能拒绝待处理的订单'})
    reason = request.form.get('reason', '').strip()
    if not reason:
        return jsonify({'code': 0, 'msg': '请填写拒绝原因'})
    order.status = 'rejected'
    order.reject_reason = reason
    order.reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'code': 1, 'msg': '订单已拒绝'})


# ─── 订单 API：发货 ───

@dashboard_bp.route('/api/orders/<int:order_id>/ship', methods=['POST'])
@admin_required
def api_order_ship(order_id):
    order = Order.query.get_or_404(order_id)
    if order.status != 'approved':
        return jsonify({'code': 0, 'msg': '只能发货已审批的订单'})
    order.status = 'shipped'
    order.shipped_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'code': 1, 'msg': '订单已标记为已发货'})


# ─── 订单 API：直接创建订单 ───

@dashboard_bp.route('/api/orders/create', methods=['POST'])
@admin_required
def api_order_create():
    user_id = request.form.get('user_id', type=int)
    receiver_name = request.form.get('receiver_name', '').strip()
    receiver_phone = request.form.get('receiver_phone', '').strip()
    receiver_address = request.form.get('receiver_address', '').strip()

    if not user_id or not receiver_name or not receiver_phone or not receiver_address:
        return jsonify({'code': 0, 'msg': '请填写完整信息和收货信息'})

    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 0, 'msg': '用户不存在'})

    # 解析商品列表: JSON 格式 [{"product_id":1,"quantity":2}, ...]
    items_raw = request.form.get('items', '[]').strip()
    try:
        import json
        items_data = json.loads(items_raw)
    except (json.JSONDecodeError, ValueError):
        return jsonify({'code': 0, 'msg': '商品数据格式错误'})

    if not items_data:
        return jsonify({'code': 0, 'msg': '请至少添加一个商品'})

    total_price = 0
    order_items = []
    for it in items_data:
        pid = it.get('product_id')
        qty = it.get('quantity', 1)
        if not pid or qty < 1:
            return jsonify({'code': 0, 'msg': '商品数据和数量无效'})
        product = Furniture.query.get(int(pid))
        if not product:
            return jsonify({'code': 0, 'msg': f'商品 ID={pid} 不存在'})
        if qty > product.stock:
            return jsonify({'code': 0, 'msg': f'商品"{product.name}"库存不足'})
        subtotal = product.price * qty
        total_price += subtotal
        order_items.append({
            'product': product,
            'quantity': qty,
            'price': product.price
        })

    order = Order(
        user_id=user_id,
        total_price=round(total_price, 2),
        status='approved',
        receiver_name=receiver_name,
        receiver_phone=receiver_phone,
        receiver_address=receiver_address,
        notes='管理员直接创建',
        reviewed_at=datetime.utcnow()
    )
    db.session.add(order)
    db.session.flush()

    for it in order_items:
        product = it['product']
        product.stock -= it['quantity']
        product.sales_count += it['quantity']
        oi = OrderItem(
            order_id=order.id,
            product_id=product.id,
            product_name=product.name,
            product_image=product.image,
            quantity=it['quantity'],
            price=it['price']
        )
        db.session.add(oi)

    db.session.commit()
    return jsonify({'code': 1, 'msg': '订单创建成功', 'order_id': order.id})


# ─── 订单 API：删除 ───

@dashboard_bp.route('/api/orders/<int:order_id>', methods=['DELETE'])
@admin_required
def api_order_delete(order_id):
    order = Order.query.get_or_404(order_id)
    # 恢复库存
    for item in order.items:
        product = Furniture.query.get(item.product_id)
        if product:
            product.stock += item.quantity
            product.sales_count = max(0, product.sales_count - item.quantity)
    db.session.delete(order)
    db.session.commit()
    return jsonify({'code': 1, 'msg': '订单已删除'})


# ─── 订单 API：对比统计（仪表盘专用） ───

STATUS_LABELS = {
    'pending': '待审批', 'approved': '已通过', 'rejected': '已拒绝',
    'shipped': '已发货', 'delivered': '已签收'
}


@dashboard_bp.route('/api/orders/stats')
@admin_required
def api_order_stats():
    """返回订单对比数据: 状态分布、分类营收、按月对比"""
    # 状态分布
    status_data = rows_to_list(
        db.session.query(Order.status, func.count(Order.id), func.coalesce(func.sum(Order.total_price), 0))
        .group_by(Order.status).all()
    )
    for row in status_data:
        row[0] = STATUS_LABELS.get(row[0], row[0])

    # 按月营收（近12个月）
    twelve_ago = datetime.utcnow() - timedelta(days=365)
    monthly = rows_to_list(
        db.session.query(
            _month_label(Order.created_at).label('month'),
            func.count(Order.id),
            func.coalesce(func.sum(Order.total_price), 0)
        ).filter(Order.created_at >= twelve_ago)
         .filter(Order.status.in_(['approved', 'shipped', 'delivered']))
         .group_by('month').order_by('month').all()
    )

    # 按商品分类的订单金额
    cat_revenue = rows_to_list(
        db.session.query(
            Furniture.category,
            func.coalesce(func.sum(OrderItem.price * OrderItem.quantity), 0)
        ).join(OrderItem, OrderItem.product_id == Furniture.id)
         .join(Order, Order.id == OrderItem.order_id)
         .filter(Order.status.in_(['approved', 'shipped', 'delivered']))
         .group_by(Furniture.category).order_by(func.sum(OrderItem.price * OrderItem.quantity).desc()).all()
    )

    return jsonify({
        'code': 1,
        'status_data': status_data,
        'monthly_data': monthly,
        'category_revenue': cat_revenue
    })
