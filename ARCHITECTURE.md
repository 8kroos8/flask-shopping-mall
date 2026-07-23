# 雅居家居 Flask 项目 — 架构文档

## 1. 项目概述

Flask 家具电商平台，包含前台商城（浏览/搜索/评分/购物车/下单）和后台管理系统（仪表盘/CRUD/AI 洞察），支持数据库持久化、单元测试全覆盖。

```
技术栈:  Flask 2.x + SQLAlchemy + MySQL + Jinja2 + jQuery + Bootstrap 4.6 + ECharts 5.5
运行端口: 8085
```

---

## 2. 项目核心亮点

### 2.1 零依赖 AI 智能决策系统

本项目的核心竞争力在于**完全不依赖第三方机器学习库**，通过纯规则引擎 + SQL 统计实现了两个实用的 AI 功能模块。

#### 智能推荐引擎 (`recommender.py`)

| 维度 | 说明 |
|------|------|
| **独特价值** | 无需 TensorFlow/PyTorch 等重量级框架，部署即用 |
| **创新点** | 多维度加权评分算法，综合 6 个维度（分类 30分 + 风格 20分 + 品牌 15分 + 价格 15分 + 销量 10分 + 评分 10分） |
| **竞争优势** | 零训练成本、零 GPU 需求、毫秒级响应，适合中小电商快速落地 |
| **用户价值** | 个性化「猜你喜欢」提升转化率，冷启动机制保障新用户体验不降级 |

**算法流程**:

```
┌─ recommend_for_user(user_id) ──────────────────────────┐
│                                                         │
│  1. 查询用户购买历史 (Order + OrderItem)                  │
│     │                                                   │
│     ├── 有历史 → 统计偏好 (类别 Counter / 风格 Counter)   │
│     │           → 候选池 = 同类商品 ∪ 同风格商品          │
│     │                                                   │
│     └── 无历史 → 冷启动: 候选池 = 热销 Top 20            │
│                                                         │
│  2. 对候选池逐项加权评分:                                 │
│     score = category_match × 30                         │
│           + style_match    × 20                         │
│           + brand_same     × 15                         │
│           + price_proximity × 15                        │
│           + sales_count    × 10~15 (percentile)         │
│           + rating         × 10                         │
│                                                         │
│  3. 排序取 Top N → 返回推荐列表                           │
└─────────────────────────────────────────────────────────┘
```

#### AI 销售洞察助手 (`insights.py`)

| 维度 | 说明 |
|------|------|
| **独特价值** | 实时数据库分析，每次请求动态计算，非离线批处理 |
| **创新点** | 5 条业务规则覆盖库存、销售、审批、营收全链路 |
| **竞争优势** | 配置即用，无需数据科学团队；建议可操作性强（直接给补货数量、降价建议） |
| **用户价值** | 店主打开仪表盘即可看到经营建议，降低决策门槛 |

### 2.2 全功能后台管理系统

一个命令即可获得完整电商后台，无需额外开发：

- **数据可视化**: 5 个 KPI 卡片 + 6 个 ECharts 图表（柱状/饼图/折线/横向柱状）
- **CRUD 全覆盖**: 用户、商品、订单三大实体的增删改查 + 分页 + 搜索 + 筛选
- **订单状态流转**: pending → approved → shipped → delivered（或 rejected）
- **图片上传**: 商品创建支持 multipart/form-data 图片上传
- **权限守卫**: `@admin_required` 装饰器统一拦截未登录请求

### 2.3 交互式评分系统

| 维度 | 说明 |
|------|------|
| **实现方式** | 前端 5 颗星 Font Awesome 图标 + jQuery hover/click 事件 + AJAX POST |
| **后端保障** | Review 表 UNIQUE(user_id, product_id) 约束，一人一票 |
| **实时更新** | 提交后自动重算 `AVG(score)` 写入 `Furniture.rating` |
| **用户价值** | 直观的 5 星交互，即时反馈评分结果 |

### 2.4 轻量级架构设计

| 优势 | 具体体现 |
|------|---------|
| **零外部 AI 依赖** | 推荐和洞察均不依赖 sklearn/pandas/numpy，部署极简 |
| **蓝图解耦** | 4 个蓝图各自独立，可单独拆分为微服务 |
| **数据库直连** | SQLAlchemy ORM 透明操作，无缓存层、无消息队列 |
| **前端零框架** | jQuery + Bootstrap，兼容所有主流浏览器，无打包构建步骤 |
| **测试完备** | 69 个用例，覆盖权限、CRUD、Session 隔离、边界情况 |

---

## 3. 主要技术实现

### 3.1 关键技术栈

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| **Web 框架** | Flask | 2.x | 微框架，灵活可控，学习成本低 |
| **ORM** | Flask-SQLAlchemy | 3.x | 与 Flask 深度集成，支持 MySQL  |
| **数据库** | MySQL | 5.7/8.0 | 关系型，支持事务，适合电商场景 |
| **数据库驱动** | PyMySQL | 1.x | 纯 Python 实现，无需编译 |
| **模板引擎** | Jinja2 | (Flask 内置) | 继承、宏、过滤器，与 Flask 无缝集成 |
| **前端 UI** | Bootstrap | 4.6.2 | 响应式栅格，深色主题适配 |
| **图表库** | ECharts | 5.5.0 | 国产成熟方案，交互丰富，dark 主题 |
| **前端交互** | jQuery | 3.6.4 | DOM 操作、AJAX、事件代理 |
| **测试框架** | pytest | 7+ | fixture 机制强大，参数化测试 |
| **图标库** | Font Awesome | 5.15 | 矢量图标，CSS 控制颜色/大小 |

### 3.2 架构设计详解

#### 分层架构

```
┌────────────────────────────────────────────────────┐
│                   表示层 (Presentation)               │
│  13 个 Jinja2 模板 + 2 个静态资源 (CSS + JS)          │
│  Bootstrap 4.6 响应式布局 + ECharts 5.5 数据可视化     │
├────────────────────────────────────────────────────┤
│                   路由层 (Routing)                    │
│  app.py — 4 蓝图注册 + 应用工厂                       │
│  views/home.py | user.py | cart.py | dashboard.py    │
├────────────────────────────────────────────────────┤
│                   业务逻辑层 (Business)                │
│  recommender.py — 推荐算法                            │
│  insights.py   — 洞察规则引擎                         │
│  Cookie/Session 认证管理                              │
├────────────────────────────────────────────────────┤
│                   数据访问层 (Data Access)             │
│  models.py — 6 个 ORM 模型                            │
│  Flask-SQLAlchemy — Unit of Work + Identity Map     │
├────────────────────────────────────────────────────┤
│                   数据层 (Data)                       │
│  MySQL 8.0 — InnoDB 引擎，utf8mb4 编码               │
│  6 张数据表 + 外键约束 + UNIQUE 索引                   │
└────────────────────────────────────────────────────┘
```

#### 认证架构

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  普通用户     │────→│ Cookie 认证   │────→│ 前台功能     │
│  (test/demo) │     │ {user_id,name}│     │ 浏览/购物/评分│
└─────────────┘     └──────────────┘     └─────────────┘

┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  管理员       │────→│ Session 认证  │────→│ 后台管理     │
│  (kroos)    │     │ {is_admin:True}│    │ CRUD/仪表盘  │
└─────────────┘     └──────────────┘     └─────────────┘
```

**设计考量**:
- 普通用户用 Cookie: 跨请求无状态，不占用服务端内存
- 管理员用 Session: 服务端存储更安全，`@admin_required` 装饰器统一拦截
- Kroos 用户名硬编码: 简单场景下避免引入 RBAC 表，降低复杂度

### 3.3 核心算法深度解析

#### 推荐引擎加权评分算法

```python
def _score(product, user_prefs, reference_price):
    score = 0
    # 分类匹配 — 权重最高 (用户偏好决定)
    if product.category in user_prefs['categories']:
        score += 30 + 5 * user_prefs['categories'][product.category]

    # 风格匹配 — 审美偏好
    if product.style in user_prefs['styles']:
        score += 20

    # 品牌一致性 — 品牌忠诚度
    if product.brand in user_prefs['brands']:
        score += 15

    # 价格相似度 — 消费能力匹配 (高斯衰减)
    if reference_price > 0 and product.price > 0:
        ratio = min(product.price, reference_price) / max(product.price, reference_price)
        score += round(ratio * 15)  # 0~15 分

    # 销量加权 — 社会证明 (百分位映射 0~15)
    score += round(product.sales_count / max_sales * 15) if max_sales > 0 else 0

    # 评分加权 — 口碑信号
    score += round(product.rating / 5 * 10) if product.rating else 0

    return score
```

**设计思想**: 每个维度的权重反映了电商业务中对 "用户会买什么" 的认知：
- 同类商品最优先（用户有明确需求类别）
- 风格紧随其后（审美一致性）
- 品牌忠诚度较低（家具购买频次低）
- 价格敏感（消费力约束）
- 销量和评分作为从众信号

#### 洞察规则引擎

```python
# 规则 1: 库存预警 — 动态阈值
# 不设固定值，而是根据实际销售速率动态计算
monthly_sales = SUM(OrderItem.quantity) WHERE category = X AND date >= 30days_ago
if stock < monthly_sales * 0.5:   # 库存撑不过 15 天
    alert(f"建议补货 {int(monthly_sales - stock)} 件")

# 规则 2: 滞销品检测 — 多条件联合
# 避免误报: 新上架商品 / 库存为0的商品 / 偶尔有销量的商品
WHERE created_at <= 90days_ago
  AND sales_count < 3
  AND stock > 0

# 规则 5: 营收环比 — 百分比阈值
# 仅当变动 >10% 才提示，避免微小波动刷屏
change = (this_month / last_month - 1) * 100
if abs(change) > 10:
    alert(方向 + 幅度)
```

### 3.4 技术难点与解决方案

| 难点 | 问题描述 | 解决方案 |
|------|---------|---------|
| **MySQL Decimal 与 Python float 不兼容** | `Decimal * float` 抛出 TypeError | 数据从数据库取出后统一 `float()` 转换 |
| **冷启动问题** | 新用户无购买历史，推荐为空 | 降级策略: 无历史 → `sales_count DESC` 热销 Top 20 |
| **评分去重** | 同一用户可能重复投票 | Review 表 UNIQUE(user_id, product_id) 约束，POST 端 UPSERT 逻辑 |
| **测试 Session 隔离** | Flask 测试客户端共享 Cookie 空间 | `pytest.fixture(scope='function')` 保证每个测试独立 app 上下文 |
| **后台路由守卫** | 17 条 API 路由需要统一权限拦截 | `@admin_required` 装饰器 + `before_request` 检查 `session['is_admin']` |
| **ECharts 暗色主题** | 默认白色背景与后台深色不协调 | 自定义 `dark` 主题色值，统一 `#14222e` 背景 + `#bdc3c7` 文字 |
| **商品图片上传** | multipart/form-data 与普通表单混合 | `request.files['image']` 单独处理，UUID 重命名防冲突，存入 `static/images/` |
| **订单状态流转原子性** | 审批时需同步扣库存、加销量 | 三者在同一请求内顺序执行，失败即回滚 (SQLAlchemy session.rollback) |
| **模版注释兼容** | `{# ... #}` 不能出现在 `{% extends %}` 之后 | 所有模板注释放在 `{% extends %}` 之前，确保 Jinja2 解析正确 |

### 3.5 数据库设计

```
┌──────────────┐       ┌──────────────┐
│   Furniture   │       │     User     │
│──────────────│       │──────────────│
│ id       PK  │       │ id       PK  │
│ name         │       │ name    UNIQ │
│ category     │       │ password     │
│ brand        │       │ email        │
│ material     │       │ phone        │
│ color        │       │ address      │
│ style        │       │ created_at   │
│ price        │       └──────┬───────┘
│ original_price│             │
│ description  │       ┌──────┴──────────────┐
│ image        │       │                     │
│ stock        │  ┌────────────┐   ┌────────────┐
│ sales_count  │  │  CartItem  │   │   Order    │
│ rating       │  │───────────│   │────────────│
│ is_featured  │  │ id    PK   │   │ id     PK  │
│ is_new       │  │ user_id FK │   │ user_id FK │
│ created_at   │  │ product_id │   │ total_price│
└──────┬───────┘  │ quantity   │   │ status     │
       │          └────────────┘   │ created_at │
       │                           └─────┬──────┘
       │                                 │
       │          ┌────────────┐          │
       ├──────────│ OrderItem  │──────────┘
       │          │────────────│
       │          │ id     PK  │
       │          │ order_id FK│
       └──────────│ product_id │
                  │ quantity   │
       ┌──────────│ price      │
       │          └────────────┘
       │
  ┌────────────┐
  │  Review    │
  │────────────│
  │ id     PK  │
  │ user_id FK │
  │ product_id │
  │ score     │
  │ created_at │
  │ UNIQUE(u,p)│
  └────────────┘
```

**设计原则**:
- **三大实体**: Furniture / User / Order，通过外键关联
- **冗余字段**: `Furniture.sales_count`、`Furniture.rating` 避免高频 JOIN 计算
- **订单快照**: `OrderItem.price` 存储下单时价格，防止后续改价影响历史记录
- **软约束**: 评分 UNIQUE 由数据库层面保证，ORM 层面额外校验

### 3.6 性能优化策略

| 策略 | 场景 | 实现 |
|------|------|------|
| **计数器冗余** | 销量/评分高频读取 | `sales_count` + `rating` 在订单审批/评分提交时同步更新 |
| **分页查询** | 商品列表、订单列表 | SQLAlchemy `.paginate(page, per_page)` |
| **索引策略** | 分类筛选、品牌搜索 | `category`, `brand`, `sales_count` 建议加索引 |
| **连接池复用** | 数据库连接 | SQLAlchemy 默认 QueuePool，`pool_size=5` |
| **延迟加载** | 订单明细 | OrderItem 使用 `lazy='dynamic'`，按需查询 |
| **聚合前置** | 仪表盘统计 | 6 个图表数据在 `index()` 中一次性查询，避免模板内再查 |

---

## 4. 模块依赖关系图

```
                        ┌─────────────────┐
                        │     app.py      │  ← 应用入口,注册蓝图,启动服务器
                        └───────┬─────────┘
                                │ from
                ┌───────────────┼───────────────┐
                ▼               ▼               ▼
        ┌──────────┐    ┌──────────┐    ┌──────────┐
        │settings.py│   │ models.py│    │  views/  │
        │(配置+db)  │◄──│(6个ORM)  │    │(4个蓝图) │
        └──────────┘    └────┬─────┘    └────┬─────┘
                             │               │
                             │    ┌──────────┼──────────┬──────────┐
                             │    ▼          ▼          ▼          ▼
                             │  home.py   user.py   cart.py   dashboard.py
                             │  (前台)    (认证)    (购物车)   (后台管理)
                             │    │          │          │          │
                             │    │    ┌─────┴─────┐    │          │
                             │    ▼    ▼           ▼    ▼          ▼
                             │  recommender.py       insights.py
                             │  (推荐引擎)           (AI洞察)
                             │
                ┌────────────┼────────────┐
                ▼            ▼            ▼
          init_db.py   seed_orders.py  tests/
          (建表+种子)   (订单模拟)     (69个测试)
```

---

## 5. 核心模块详解

### 5.1 `app.py` — 应用入口

- **角色**: 项目启动器
- **职责**: 创建 Flask 实例，加载 `Config`，初始化 `db`，注册 4 个蓝图，启动 `app.run(port=8085, debug=True)`

| 蓝图 | 变量名 | URL 前缀 | 来源 |
|------|--------|----------|------|
| 前台展示 | `index_page` | `/` | `views/home.py` |
| 用户认证 | `user_page` | `/` | `views/user.py` |
| 购物车订单 | `cart_page` | `/` | `views/cart.py` |
| 后台管理 | `dashboard_bp` | `/dashboard` | `views/dashboard.py` |

**依赖**: `settings.Config`, `settings.db`, `models.*`, `views.*`

---

### 5.2 `settings.py` — 全局配置

- **角色**: 基础设施层
- **输出**: `db` (全局 SQLAlchemy 实例), `Config` (Flask 配置类)

```
settings.py
  ├── Config.SECRET_KEY           → Flask session 加密
  ├── Config.SQLALCHEMY_DATABASE_URI → MySQL 连接串
  └── db = SQLAlchemy()           → 被 models.py / app.py 导入
```

---

### 5.3 `models.py` — 数据模型层 (ORM)

- **角色**: 数据定义中心，被所有视图模块依赖
- **6 个模型**: `Furniture`, `User`, `CartItem`, `Order`, `OrderItem`, `Review`

```
models.py
  │
  ├── Furniture ───────────── 家具商品 (20+ 字段含评分/销量)
  │
  ├── User ────────────────── 用户表 (用户名/密码/邮箱/电话/地址)
  │     │
  │     ├── CartItem ──────── 购物车 (FK→user, FK→furniture)
  │     │
  │     ├── Order ─────────── 订单 (FK→user, 5 状态流转)
  │     │     │
  │     │     └── OrderItem ── 订单明细 (FK→order, FK→furniture)
  │     │
  │     └── Review ────────── 评分表 (FK→user, FK→furniture, UNIQUE)
  │
  └── 被以下模块导入:
        views/home.py, views/user.py, views/cart.py, views/dashboard.py
        recommender.py, insights.py
        init_db.py, seed_orders.py
        tests/conftest.py, tests/test_*.py
```

**状态流转**:
```
pending → approved → shipped → delivered
  └─→ rejected (终态)
```

---

### 5.4 视图层 (views/)

#### 5.4.1 `views/home.py` — 前台展示蓝图

| 路由 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 首页 (精选/新品/热销 + 猜你喜欢) |
| `/products` | GET | 商品列表 (分类/品牌/价格/排序/分页) |
| `/category/<name>` | GET | 分类商品页 |
| `/product/<id>` | GET | 商品详情 + 智能推荐 |
| `/product/<id>/rate` | POST | 提交评分 |
| `/product/<id>/rating` | GET | 查询评分 |
| `/search` | POST | 关键词搜索 |

**依赖**: `recommender.py`, `models.py (Furniture/Review/User)`

**模板**: `index.html`, `list.html`, `detail.html`

---

#### 5.4.2 `views/user.py` — 用户认证蓝图

| 路由 | 方法 | 功能 |
|------|------|------|
| `/register` | POST | 注册 (Cookie 持久化) |
| `/login` | POST | 登录 (kroos 自动获 admin 权限) |
| `/logout` | GET | 登出 |
| `/user/<name>` | GET | 个人中心 |
| `/user/update` | POST | 更新资料 |

**依赖**: `models.User`, `views/cart.py (get_current_user)`

**模板**: `user.html`

---

#### 5.4.3 `views/cart.py` — 购物车订单蓝图

| 路由 | 方法 | 功能 |
|------|------|------|
| `/cart` | GET | 购物车页 |
| `/cart/add` | POST | 加入购物车 |
| `/cart/update/<id>` | POST | 更新数量 |
| `/cart/remove/<id>` | POST | 移除商品 |
| `/checkout` | GET | 结算页 |
| `/order/create` | POST | 创建订单 |
| `/orders` | GET | 我的订单 |

**辅助函数**: `get_current_user()` — 从 Cookie 获取当前用户

**依赖**: `models.py (CartItem/Order/OrderItem/Furniture/User)`

**模板**: `cart.html`, `checkout.html`, `orders.html`

---

#### 5.4.4 `views/dashboard.py` — 后台管理蓝图

**权限控制**: `@admin_required` 装饰器 (检查 `session['is_admin']`)

| 区域 | 路由 | 功能 |
|------|------|------|
| **登录** | `GET\|POST /dashboard/login` | 后台登录 |
| | `GET /dashboard/logout` | 退出后台 |
| **仪表盘** | `GET /dashboard/` | 5 KPI + 6 图表 + AI 洞察 |
| **用户管理** | `GET /dashboard/users` | 用户管理页 |
| | `GET\|POST\|PUT\|DELETE /dashboard/api/users/*` | 用户 CRUD |
| **商品管理** | `GET /dashboard/products` | 商品管理页 |
| | `GET\|POST\|PUT\|DELETE /dashboard/api/products/*` | 商品 CRUD (含图片上传) |
| **订单管理** | `GET /dashboard/orders` | 订单管理页 |
| | `GET\|POST /dashboard/api/orders/*` | 订单 CRUD + 审批/拒绝/发货 |

**依赖**: `insights.py`, `models.py`

**模板**: `dashboard.html`, `admin_login.html`, `admin_users.html`, `admin_products.html`, `admin_orders.html`

---

### 5.5 AI 功能模块

#### 5.5.1 `recommender.py` — 智能推荐引擎

- **核心算法**: 加权评分排序 (纯 Python，零外部依赖)
- **权重**: 分类(30-35) > 风格(20) > 品牌(15) > 价格(15) > 销量(10-15) > 评分(10)
- **冷启动**: 无购买记录用户降级为热销排行

```
recommend_for_product(product, limit=4)
  → 基于单品属性推荐相似商品

recommend_for_user(user_id, limit=4)
  → 分析购买历史 → 偏好识别 → 匹配推荐
  → 无历史 → 降级为 sales_count DESC
```

**被调用**: `views/home.py` 的 `index()` 和 `product_detail()`

**依赖**: `models.py (Furniture/Order/OrderItem/Review)`

---

#### 5.5.2 `insights.py` — AI 销售洞察助手

- **核心**: 规则引擎，基于数据库实时统计，零外部依赖
- **输出**: 最多 6 条 `{type, icon, text}` 结构

| # | 规则 | 触发条件 | 颜色 |
|---|------|---------|------|
| 1 | 库存预警 | 分类库存 < 近30天销量×0.5 | 🟠/🔴 |
| 2 | 滞销品检测 | 上架>90天 + 销量<3 + 有库存 | 🔵 |
| 3 | 爆款排行 | 销量 Top 3 | 🟢 |
| 4 | 待审批堆积 | pending ≥ 5 笔 | 🟠 |
| 5 | 营收环比 | 本月 vs 上月 >10% 变动 | 🟢/🔴 |

**被调用**: `views/dashboard.py` 的 `index()` 渲染仪表盘

**依赖**: `models.py (Furniture/Order/OrderItem)`

---

### 5.6 数据库脚本
| 文件 | 功能 | 调用关系 |
|------|------|---------|
| `init_db.py` | 建表 + 种子数据 (20 商品 + 3 用户) | `→ app.py → models.py` |
| `seed_orders.py` | 插入模拟订单 (20 条, 5 状态, 6 个月) | `→ app.py → models.py` |
| `db_mysql.sql` | SQL 等价建表脚本 | 独立执行 |

---

### 5.7 静态资源

| 文件 | 类型 | 功能 |
|------|------|------|
| `static/css/style.css` | CSS | 全局样式 (深色主题, Bootstrap 4.6) |
| `static/css/bootstrap.min.css` | CSS | Bootstrap 框架 |
| `static/js/main.js` | JS | 登录/注册 AJAX, 购物车操作, 搜索 |
| `static/js/bootstrap.bundle.min.js` | JS | Bootstrap JS |
| `static/js/jquery-3.6.4.min.js` | JS | jQuery |
| `static/images/` | 图片 | 商品图片上传目录 |

---

### 5.8 测试层 (tests/)

```
tests/
  ├── __init__.py          → 包标记, pytest 自动发现
  ├── conftest.py          → 公共夹具 (app, client, admin_client)
  │     ├── app fixture    → create_app() 测试实例
  │     ├── client fixture → Flask 测试客户端
  │     └── 种子数据        → 2 商品 + 1 用户
  │
  ├── test_admin_auth.py   → 管理员认证 + 后台接口 (46 用例)
  └── test_product_crud.py → 商品 CRUD (23 用例)
```

**测试覆盖**:
- 权限守卫 (未登录 → 302)
- API 完整性 (响应格式/字段)
- CRUD 流程 (创建/更新/删除/列表)
- Session 隔离 (多客户端)
- 边界情况 (不存在 ID / 空字段 / 多次更新)

---

## 6. 模板继承树

```
layout.html (母版 — 导航栏/页脚/弹窗)
  ├── index.html          首页
  ├── list.html           商品列表/分类
  ├── detail.html         商品详情 (含评分+推荐)
  ├── cart.html           购物车
  ├── checkout.html       结算页
  ├── orders.html         我的订单
  ├── user.html           个人中心
  ├── dashboard.html      仪表盘 (KPI+图表+AI洞察)
  ├── admin_login.html    后台登录
  ├── admin_users.html    用户管理
  ├── admin_products.html 商品管理
  └── admin_orders.html   订单管理
```

---

## 7. 数据流示意

```
用户请求
  │
  ▼
app.py (路由分发)
  │
  ├── 前台请求 ──→ views/home.py ──→ recommender.py ──→ models.py ──→ MySQL
  │                  │
  │                  └──→ templates/*.html (Jinja2 渲染)
  │
  ├── 认证请求 ──→ views/user.py ──→ models.User ──→ Cookie/Session
  │
  ├── 购物车请求 ──→ views/cart.py ──→ CartItem/Order/OrderItem ──→ MySQL
  │
  └── 后台请求 ──→ views/dashboard.py
                    ├── insights.py (AI 洞察)
                    ├── models.* (CRUD 操作)
                    └── templates/admin_*.html (后台页面)
```

---

## 8. 文件清单

| 类别 | 文件 | 数量 |
|------|------|------|
| 入口 + 配置 | `app.py`, `settings.py` | 2 |
| 数据模型 | `models.py` | 1 |
| 视图蓝图 | `views/__init__.py`, `home.py`, `user.py`, `cart.py`, `dashboard.py` | 5 |
| AI 模块 | `recommender.py`, `insights.py` | 2 |
| 数据库脚本 | `init_db.py`, `seed_orders.py`, `db_mysql.sql` | 3 |
| 模板 | 13 个 `.html` | 13 |
| 静态资源 | `style.css`, `main.js` + 库文件 | 5 |
| 测试 | `__init__.py`, `conftest.py`, `test_*.py` | 4 |
| **合计** | | **35** |


---

## 9. 环境搭建

### 9.1 前置要求

| 软件 | 版本要求 | 说明 |
|------|---------|------|
| Python | 3.9+ | 推荐 3.10~3.12 |
| MySQL | 5.7+ / 8.0 | 默认连接 127.0.0.1:3306 |
| pip | 22+ | Python 包管理器 |

### 9.2 安装依赖

```bash
# 进入项目目录
cd "f:\python file about flask 3\furniture"

# 安装依赖包
pip install flask flask-sqlalchemy pymysql

# 测试依赖
pip install pytest
```

### 9.3 配置数据库

1. 确保 MySQL 服务已启动
2. 创建数据库（需与 `settings.py` 中一致）:

```sql
CREATE DATABASE IF NOT EXISTS furniture
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
```

3. 若密码非默认，编辑 [settings.py](file:///f:/python%20file%20about%20flask%203/furniture/settings.py) 中的连接串:

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@127.0.0.1:3306/furniture?charset=utf8mb4'
```

### 9.4 初始化数据

```bash
# 方式一: Python 脚本 (推荐)
python init_db.py         # 建表 + 插入 20 件商品 + 3 个用户
python seed_orders.py     # 插入 20 条模拟订单

# 方式二: 直接执行 SQL
# mysql -u root -p furniture < db_mysql.sql
```

---

## 10. 启动运行

```bash
python app.py
```

控制台输出类似:
```
 * Running on http://127.0.0.1:8085
 * Debug mode: on
```

打开浏览器访问:
| 页面 | 地址 |
|------|------|
| 前台首页 | `http://127.0.0.1:8085/` |
| 商品列表 | `http://127.0.0.1:8085/products` |
| 后台登录 | `http://127.0.0.1:8085/dashboard/login` |

---

## 11. 用户角色与权限

### 11.1 预置账号

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| **kroos** | 123456 | 管理员 | 前台 + 后台全部功能 |
| test | 123456 | 普通用户 | 前台功能 (浏览/购物/评分) |
| demo | 123456 | 普通用户 | 前台功能 (浏览/购物/评分) |

### 11.2 认证机制

```
前台用户 ──→ Cookie 存储 (user_id + name)
              POST /register  → 自动登录 (Set-Cookie)
              POST /login     → 验证密码 → Set-Cookie

管理员   ──→ Session 存储 (session['is_admin'] = True)
              POST /dashboard/login → kroos 自动获得管理员权限
              @admin_required 装饰器守卫所有后台路由
```

### 11.3 登录流程

1. **前台**: 点击导航栏「登录」→ 弹窗输入用户名密码 → AJAX POST `/login` → Cookie 写入 → 页面刷新
2. **后台**: 访问 `/dashboard/login` → 输入 kroos / 123456 → POST → Session 写入 → 重定向到仪表盘
3. **退出后台**: 点击「退出后台」→ `/dashboard/logout` → Session 清除 → 重定向到登录页

---

## 12. 功能走查

### 12.1 前台商城

#### 首页 (`/`)
- 精选推荐: `is_featured=True` 的 4 件商品
- 新品上市: `is_new=True` 的 4 件商品
- 热销排行: `sales_count DESC` 前 6 名
- **猜你喜欢**: 已登录用户显示个性化推荐，未登录显示热销

#### 商品浏览
- 全部商品 `/products` — 分页 + 分类筛选 + 品牌筛选 + 价格范围 + 排序
- 分类浏览 `/category/<name>` — 沙发 / 床 / 桌椅 / 灯具 / 装饰 / 储物 等
- 关键词搜索 — 导航栏输入 → AJAX 下拉建议 → 点击跳转搜索页

#### 商品详情 (`/product/<id>`)
- 商品图片、名称、品牌、材质、颜色、风格
- 现价 / 原价（显示折扣）
- **交互式评分**: 点击 5 颗星 → AJAX POST 提交 → 实时更新均分
- **智能推荐**: 底部展示 4 件推荐商品
- 加入购物车按钮

#### 购物流程
```
商品详情 → 加入购物车 → 购物车页(调整数量)
  → 结算页(确认地址) → 创建订单(pending) → 我的订单
```

#### 我的订单 (`/orders`)
- 状态标签: 待审批(pending) / 已通过(approved) / 已拒绝(rejected) / 配送中(shipped) / 已签收(delivered)
- 分页显示 + 订单商品明细

### 12.2 AI 功能

#### 智能推荐 (首页 + 详情页)
- 首页: 根据购买历史推荐个性化商品 (分析购买类别/风格偏好)
- 详情页: 根据当前商品推荐同类/同风格/同品牌商品
- 冷启动: 新用户自动降级为热销排行

#### AI 销售洞察 (后台仪表盘)
- 库存预警: 某分类库存不足 → 建议补货
- 滞销品: 上架 90 天仅售 <3 件 → 建议降价
- 爆款排行: 销量 Top 3 → 建议首页置顶
- 待审批堆积: pending ≥ 5 → 提醒处理
- 营收环比: 本月 vs 上月趋势预警

---

## 13. 后台管理指南

### 13.1 数据可视化仪表盘

访问 `/dashboard/` 可查看:
- **5 个 KPI**: 商品总数、注册用户、订单总数、待审批、有效营收
- **6 个图表**: 分类柱状图 / 价格饼图 / 品牌销量 / 订单状态 / 月度营收 / 分类营收
- **AI 经营建议**: 实时智能洞察

### 13.2 用户管理 (`/dashboard/users`)

| 功能 | 说明 |
|------|------|
| 查看列表 | 所有注册用户 (姓名 / 邮箱 / 电话 / 地址) |
| 创建用户 | 填写表单 → POST API |
| 编辑用户 | 点击编辑 → 修改资料 → PUT API |
| 删除用户 | 点击删除 → 确认 → DELETE API |

### 13.3 商品管理 (`/dashboard/products`)

| 功能 | 说明 |
|------|------|
| 查看列表 | 所有商品 (名称 / 分类 / 品牌 / 价格 / 库存 / 销量) |
| 创建商品 | 填写表单 + 可选上传图片 |
| 编辑商品 | 全字段 / 部分字段 (未填字段保持原值) |
| 删除商品 | 确认后删除 |

### 13.4 订单管理 (`/dashboard/orders`)

| 功能 | 说明 |
|------|------|
| 查看列表 | 搜索 (用户名/订单号) + 状态筛选 + 分页 |
| 审批通过 | 扣减库存 + 增加商品销量 |
| 拒绝 | 标记为 rejected，释放商品库存 |
| 发货 | 标记为 shipped |
| 创建订单 | 管理员直接为指定用户创建订单 |
| 删除订单 | 支持级联删除关联的 OrderItem |
| 订单统计 | `/dashboard/api/orders/stats` 返回状态统计 JSON |

**订单状态流转**:
```
用户下单 → pending → [审批] approved → [发货] shipped → [用户确认] delivered
                         ↘ rejected (终态)
```

---

## 14. 测试指南

### 14.1 运行测试

```bash
# 运行全部测试
python -m pytest tests/ -v

# 只运行认证测试
python -m pytest tests/test_admin_auth.py -v

# 只运行商品 CRUD 测试
python -m pytest tests/test_product_crud.py -v

# 静默模式 (只看结果)
python -m pytest tests/ -q
```

### 14.2 测试统计

| 测试文件 | 用例数 | 覆盖范围 |
|----------|--------|---------|
| `test_admin_auth.py` | 46 | 登录成功/失败、权限守卫、Session 隔离、11 条受保护路由 |
| `test_product_crud.py` | 23 | 权限、创建、更新、删除、列表 |
| **合计** | **69** | |

### 14.3 核心验证点

- 未登录访问 `/dashboard/*` → 302 重定向到登录页
- 错误凭据登录失败 → `code=0`，Session 未设置
- Kroos 登录后访问所有受保护路由 → 200 OK
- 多客户端 Session 独立不污染
- 商品 CRUD: 创建 → 验证字段 → 更新 → 验证部分保留 → 删除 → 验证不存在
- 列表 API 返回完整字段结构

---

## 15. API 接口速查

### 15.1 前台 API

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/products` | 商品列表 (筛选+分页) | 无 |
| GET | `/category/<name>` | 分类商品 | 无 |
| GET | `/product/<id>` | 商品详情+推荐 | 无 |
| POST | `/product/<id>/rate` | 提交评分 (score:1-5) | Cookie |
| GET | `/product/<id>/rating` | 查询评分 | Cookie(可选) |
| POST | `/search` | 关键词搜索 (kw) | 无 |
| POST | `/register` | 用户注册 | 无 |
| POST | `/login` | 用户登录 | 无 |
| POST | `/user/update` | 更新个人资料 | Cookie |
| POST | `/cart/add` | 加入购物车 | Cookie |
| POST | `/cart/update/<id>` | 更新购物车数量 | Cookie |
| POST | `/cart/remove/<id>` | 移除购物车商品 | Cookie |
| POST | `/order/create` | 创建订单 | Cookie |

### 15.2 后台 API

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET/POST | `/dashboard/login` | 管理员登录 | 无 |
| GET | `/dashboard/logout` | 退出后台 | 无 |
| GET | `/dashboard/api/users` | 用户列表 | admin |
| POST | `/dashboard/api/users/create` | 创建用户 | admin |
| PUT | `/dashboard/api/users/<id>` | 更新用户 | admin |
| DELETE | `/dashboard/api/users/<id>` | 删除用户 | admin |
| GET | `/dashboard/api/products` | 商品列表 | admin |
| POST | `/dashboard/api/products/create` | 创建商品 | admin |
| PUT | `/dashboard/api/products/<id>` | 更新商品 | admin |
| DELETE | `/dashboard/api/products/<id>` | 删除商品 | admin |
| GET | `/dashboard/api/orders` | 订单列表 | admin |
| POST | `/dashboard/api/orders/<id>/approve` | 审批通过 | admin |
| POST | `/dashboard/api/orders/<id>/reject` | 拒绝订单 | admin |
| POST | `/dashboard/api/orders/<id>/ship` | 发货 | admin |
| POST | `/dashboard/api/orders/create` | 创建订单 | admin |
| DELETE | `/dashboard/api/orders/<id>` | 删除订单 | admin |
| GET | `/dashboard/api/orders/stats` | 订单统计 | admin |

---

## 16. 常见问题

### Q: 运行 `init_db.py` 报 "Table already exists"?
**A**: 脚本内置幂等逻辑，已存在数据时跳过插入，不会报错。

### Q: 种子数据不够，想重置?
**A**: 手动清空表后重新运行:
```sql
DROP TABLE IF EXISTS review, order_item, `order`, cart_item, user, furniture;
```
然后重新 `python init_db.py && python seed_orders.py`

### Q: 如何新增商品分类?
**A**: 在后台 `/dashboard/products` 创建商品时直接填写新分类名，分类是字符串字段无枚举限制。

### Q: 评分星星不生效?
**A**: 检查浏览器是否已登录 (Cookie 中有 `user_id`)，评分需要前端 AJAX POST 携带有效 Cookie。

### Q: 推荐引擎对新用户显示什么?
**A**: 冷启动机制: 无购买记录时降级为 `sales_count DESC` 热销排行。

### Q: 后台仪表盘显示"一切正常"?
**A**: 当所有 5 条洞察规则均不触发 (库存充足、无滞销品、pending<5、营收稳定) 时显示此提示。

### Q: 如何修改管理员密码?
**A**: 当前管理员 `kroos` 的密码在 `init_db.py` 中硬编码。如需修改，更新该脚本后重新初始化，或通过后台用户管理编辑。

### Q: 测试失败如何排查?
**A**: 
1. 确认 MySQL 服务运行中
2. 确认测试数据库 `furniture` 可连接 (密码正确)
3. 确认依赖已安装: `pip install flask flask-sqlalchemy pymysql pytest`

