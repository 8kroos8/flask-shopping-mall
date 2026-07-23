"""
views/home.py — 前台展示蓝图 (index_page)
==========================================
蓝图前缀: /
主要路由:
  GET  /                          — 首页 (精选/新品/热销 + 猜你喜欢)
  GET  /products                  — 商品列表 (分类/品牌/价格筛选 + 排序 + 分页)
  GET  /category/<name>           — 分类商品页
  GET  /product/<id>              — 商品详情 (含智能推荐)
  POST /product/<id>/rate         — 提交评分 (需登录,自动重算平均值)
  GET  /product/<id>/rating       — 查询评分 (当前用户是否已评分)
  POST /search                    — 关键词搜索

关联: recommender.py (推荐引擎), models.py (Furniture/Review/User), templates/
"""

from flask import Blueprint, render_template, request, jsonify
from sqlalchemy import func
from models import Furniture, User, Review, db
from recommender import recommend_for_product, recommend_for_user

index_page = Blueprint('index_page', __name__)


@index_page.route('/')
def index():
    categories = ['沙发', '床', '餐桌', '书桌', '椅子', '柜子', '灯具', '装饰']
    featured_products = Furniture.query.filter_by(is_featured=True).limit(8).all()
    new_products = Furniture.query.filter_by(is_new=True).order_by(Furniture.created_at.desc()).limit(8).all()
    hot_products = Furniture.query.order_by(Furniture.sales_count.desc()).limit(4).all()
    total_count = Furniture.query.count()

    # 已登录用户的个性化推荐
    for_you = []
    user_id = request.cookies.get('user_id')
    name = request.cookies.get('name')
    if user_id and user_id != '0':
        user = User.query.get(int(user_id))
    elif name:
        user = User.query.filter_by(name=name).first()
    else:
        user = None
    if user:
        for_you = recommend_for_user(user.id, limit=4)

    return render_template('index.html',
                           categories=categories,
                           featured_products=featured_products,
                           new_products=new_products,
                           hot_products=hot_products,
                           for_you=for_you,
                           total_count=total_count)


@index_page.route('/products')
def product_list():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    category = request.args.get('category', '')
    brand = request.args.get('brand', '')
    sort = request.args.get('sort', 'default')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)

    query = Furniture.query
    if category:
        query = query.filter_by(category=category)
    if brand:
        query = query.filter_by(brand=brand)
    if min_price is not None:
        query = query.filter(Furniture.price >= min_price)
    if max_price is not None:
        query = query.filter(Furniture.price <= max_price)

    if sort == 'price_asc':
        query = query.order_by(Furniture.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Furniture.price.desc())
    elif sort == 'sales':
        query = query.order_by(Furniture.sales_count.desc())
    elif sort == 'newest':
        query = query.order_by(Furniture.created_at.desc())
    else:
        query = query.order_by(Furniture.id.desc())

    pagination = query.paginate(page=page, per_page=per_page)
    products = pagination.items

    all_categories = [r[0] for r in db.session.query(Furniture.category).distinct().all()]
    all_brands = [r[0] for r in db.session.query(Furniture.brand).distinct().all()]

    return render_template('list.html',
                           products=products,
                           pagination=pagination,
                           categories=all_categories,
                           brands=all_brands,
                           current_category=category,
                           current_brand=brand,
                           current_sort=sort,
                           min_price=min_price,
                           max_price=max_price)


@index_page.route('/category/<name>')
def category_products(name):
    page = request.args.get('page', 1, type=int)
    per_page = 12
    sort = request.args.get('sort', 'default')

    query = Furniture.query.filter_by(category=name)
    if sort == 'price_asc':
        query = query.order_by(Furniture.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Furniture.price.desc())
    elif sort == 'sales':
        query = query.order_by(Furniture.sales_count.desc())
    else:
        query = query.order_by(Furniture.id.desc())

    pagination = query.paginate(page=page, per_page=per_page)
    products = pagination.items
    all_categories = [r[0] for r in db.session.query(Furniture.category).distinct().all()]

    return render_template('list.html',
                           products=products,
                           pagination=pagination,
                           categories=all_categories,
                           brands=[],
                           current_category=name,
                           current_brand='',
                           current_sort=sort)


@index_page.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Furniture.query.get_or_404(product_id)
    related_products = recommend_for_product(product, limit=4)
    return render_template('detail.html', product=product, related_products=related_products)


@index_page.route('/product/<int:product_id>/rate', methods=['POST'])
def rate_product(product_id):
    user_id = request.cookies.get('user_id')
    name = request.cookies.get('name')
    if not user_id or user_id == '0':
        if not name:
            return jsonify({'code': 0, 'msg': '请先登录'})
        user = User.query.filter_by(name=name).first()
        if not user:
            return jsonify({'code': 0, 'msg': '请先登录'})
    else:
        user = User.query.get(int(user_id))
        if not user:
            return jsonify({'code': 0, 'msg': '请先登录'})

    score = request.form.get('score', type=int)
    if not score or score < 1 or score > 5:
        return jsonify({'code': 0, 'msg': '评分无效'})

    product = Furniture.query.get_or_404(product_id)

    review = Review.query.filter_by(user_id=user.id, product_id=product_id).first()
    if review:
        review.score = score
    else:
        review = Review(user_id=user.id, product_id=product_id, score=score)
        db.session.add(review)

    db.session.flush()

    avg_result = db.session.query(func.avg(Review.score)).filter_by(product_id=product_id).scalar()
    review_count = Review.query.filter_by(product_id=product_id).count()
    product.rating = round(float(avg_result), 1)
    db.session.commit()

    return jsonify({
        'code': 1, 'msg': '评分成功',
        'rating': product.rating, 'count': review_count, 'user_score': score
    })


@index_page.route('/product/<int:product_id>/rating')
def get_product_rating(product_id):
    product = Furniture.query.get_or_404(product_id)
    user_score = None
    user_id = request.cookies.get('user_id')
    name = request.cookies.get('name')
    if user_id and user_id != '0':
        user = User.query.get(int(user_id))
    elif name:
        user = User.query.filter_by(name=name).first()
    else:
        user = None
    if user:
        review = Review.query.filter_by(user_id=user.id, product_id=product_id).first()
        if review:
            user_score = review.score
    review_count = Review.query.filter_by(product_id=product_id).count()
    return jsonify({
        'code': 1,
        'rating': product.rating,
        'count': review_count,
        'user_score': user_score
    })


@index_page.route('/search', methods=['POST'])
def search():
    kw = request.form.get('kw', '')
    sort = request.args.get('sort', 'default')

    query = Furniture.query.filter(
        db.or_(
            Furniture.name.contains(kw),
            Furniture.brand.contains(kw),
            Furniture.category.contains(kw)
        )
    )

    if sort == 'price_asc':
        query = query.order_by(Furniture.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Furniture.price.desc())
    elif sort == 'sales':
        query = query.order_by(Furniture.sales_count.desc())
    else:
        query = query.order_by(Furniture.id.desc())

    products = query.limit(9).all()
    results = [p.to_dict() for p in products]
    return jsonify({'code': 1 if results else 0, 'data': results, 'count': len(results)})
