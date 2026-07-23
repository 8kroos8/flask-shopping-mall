# 雅居家居 Flask 项目 — API 接口文档

## 概述

| 项目 | 说明 |
|------|------|
| Base URL | `http://127.0.0.1:8085` |
| 认证方式 | 前台 `Cookie (name + user_id)` / 后台 `Session (is_admin)` |
| 请求格式 | `application/x-www-form-urlencoded` 或 `multipart/form-data` |
| 响应格式 | `application/json` |
| 通用响应结构 | `{"code": 1, "msg": "...", ...}` (1=成功, 0=失败) |

---

## 1. 前台接口

### 1.1 用户认证

#### POST `/register` — 用户注册

- **认证**: 无
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 2-15 位 |
| password | string | 是 | 至少 6 位 |
| email | string | 否 | 邮箱地址 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "注册成功"
}
```
> Cookie: `name=xxx; user_id=123; max-age=2592000`

**错误响应** (200):
```json
{"code": 0, "msg": "用户名已存在"}
{"code": 0, "msg": "用户名长度应为2-15位"}
{"code": 0, "msg": "密码长度至少6位"}
{"code": 0, "msg": "用户名和密码不能为空"}
```

---

#### POST `/login` — 用户登录

- **认证**: 无
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "登录成功"
}
```
> Cookie: `name=xxx; user_id=123; max-age=2592000`

**管理员登录** (kroos / 123456):
```json
{
  "code": 1,
  "msg": "管理员登录成功"
}
```
> 额外设置 `session['is_admin'] = True`

**错误响应** (200):
```json
{"code": 0, "msg": "用户名或密码错误"}
{"code": 0, "msg": "用户名和密码不能为空"}
```

---

#### GET `/logout` — 退出登录

- **认证**: 无
- **响应**: 302 重定向到首页，清除 `name`、`user_id` Cookie 和 `is_admin` Session

---

#### GET `/user/<name>` — 个人中心页

- **认证**: 无
- **响应**: HTML 页面 (Jinja2 渲染)

---

#### POST `/user/update` — 更新个人资料

- **认证**: Cookie (`user_id`)
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| email | string | 否 | 邮箱 |
| phone | string | 否 | 电话 |
| address | string | 否 | 地址 |

**成功响应** (200):
```json
{"code": 1, "msg": "更新成功"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "用户不存在"}
```

---

### 1.2 商品浏览

#### GET `/` — 首页

- **认证**: Cookie (可选，用于个性化推荐)
- **响应**: HTML 页面

页面数据:
- `featured_products` — 精选商品 (is_featured=True, 最多 8 件)
- `new_products` — 新品上市 (is_new=True, 最多 8 件)
- `hot_products` — 热销排行 (sales_count DESC, 4 件)
- `for_you` — 猜你喜欢 (个性化推荐, 需登录)

---

#### GET `/products` — 商品列表

- **认证**: 无
- **响应**: HTML 页面

**查询参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| category | string | 否 | 按分类筛选 |
| brand | string | 否 | 按品牌筛选 |
| sort | string | 否 | 排序: `default` / `price_asc` / `price_desc` / `sales` / `newest` |
| min_price | float | 否 | 最低价格筛选 |
| max_price | float | 否 | 最高价格筛选 |

页面数据:
- `products` — 当前页商品列表
- `pagination` — 分页对象 (pages, total, has_prev, has_next)
- `categories` — 全部分类列表
- `brands` — 全部品牌列表

---

#### GET `/category/<name>` — 分类商品页

- **认证**: 无
- **响应**: HTML 页面

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| name | string | 分类名称 (如: 沙发、床、桌椅) |

**查询参数**: 同 `/products` (page, sort)

---

### 1.3 商品详情与评分

#### GET `/product/<id>` — 商品详情

- **认证**: 无
- **响应**: HTML 页面

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 商品 ID |

页面数据:
- `product` — 商品完整信息
- `related_products` — 智能推荐的 4 件关联商品

---

#### POST `/product/<id>/rate` — 提交评分

- **认证**: Cookie (`user_id` 或 `name`)
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 商品 ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| score | int | 是 | 1-5 分 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "评分成功",
  "rating": 4.3,
  "count": 15,
  "user_score": 4
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "评分无效"}
```

**业务规则**:
- UNIQUE(user_id, product_id) — 一人只能投一票
- 重复提交更新原有评分 (UPSERT)
- 自动重算 `Furniture.rating = AVG(Review.score)`

---

#### GET `/product/<id>/rating` — 查询评分

- **认证**: Cookie (可选)
- **响应**: JSON

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 商品 ID |

**成功响应** (200):
```json
{
  "code": 1,
  "rating": 4.3,
  "count": 15,
  "user_score": 4
}
```
> `user_score`: 当前用户已评分则返回分数，否则 `null`

---

#### POST `/search` — 关键词搜索

- **认证**: 无
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| kw | string | 是 | 搜索关键词 (匹配名称/品牌/分类) |

**查询参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| sort | string | 否 | 排序: `default` / `price_asc` / `price_desc` / `sales` |

**成功响应** (200):
```json
{
  "code": 1,
  "data": [
    {
      "id": 1,
      "name": "北欧ins风落地花瓶",
      "category": "装饰",
      "brand": "北欧家居",
      "material": "陶瓷",
      "color": "白色",
      "style": "北欧",
      "price": 299.0,
      "original_price": 399.0,
      "description": "...",
      "image": "furniture.png",
      "stock": 50,
      "sales_count": 2103,
      "rating": 4.5,
      "is_featured": true,
      "is_new": false
    }
  ],
  "count": 5
}
```

**无结果响应** (200):
```json
{"code": 0, "data": [], "count": 0}
```

---

### 1.4 购物车

#### POST `/cart/add` — 加入购物车

- **认证**: Cookie (强制)
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | int | 是 | 商品 ID |
| quantity | int | 否 | 数量，默认 1 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "已加入购物车",
  "cart_count": 3
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "商品不存在"}
{"code": 0, "msg": "库存不足"}
{"code": 0, "msg": "超出库存数量"}
```

**业务规则**:
- 同一商品重复添加时合并数量
- 合并后数量不得超出库存上限

---

#### POST `/cart/update/<id>` — 更新数量

- **认证**: Cookie (强制)
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 购物车项 ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| quantity | int | 是 | 新数量，至少为 1 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "更新成功",
  "total_price": 1280.00,
  "item_total": 599.00
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "数量至少为1"}
{"code": 0, "msg": "购物车项不存在"}
{"code": 0, "msg": "超出库存数量"}
```

---

#### POST `/cart/remove/<id>` — 移除商品

- **认证**: Cookie (强制)
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 购物车项 ID |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "已移除",
  "total_price": 680.00,
  "cart_count": 2
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "购物车项不存在"}
```

---

### 1.5 订单

#### GET `/checkout` — 结算页

- **认证**: Cookie (强制)
- **响应**: HTML 页面
- 购物车为空时重定向到购物车页

---

#### POST `/order/create` — 创建订单

- **认证**: Cookie (强制)
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| receiver_name | string | 是 | 收货人姓名 |
| receiver_phone | string | 是 | 收货人电话 |
| receiver_address | string | 是 | 收货地址 |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "下单成功，等待管理员审批",
  "order_id": 42
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请先登录"}
{"code": 0, "msg": "请填写完整的收货信息"}
{"code": 0, "msg": "购物车为空"}
```

**业务规则**:
- 订单创建后状态为 `pending` (待审批)
- 自动生成 OrderItem 明细 (快照当前商品价格)
- 清空对应用户的购物车

---

#### GET `/orders` — 我的订单

- **认证**: Cookie (强制)
- **响应**: HTML 页面
- 按 `created_at DESC` 排序

---

## 2. 后台接口

> 所有后台接口需要 `session['is_admin'] = True`，未登录返回 302 重定向到 `/dashboard/login`

### 2.1 管理端认证

#### GET|POST `/dashboard/login` — 管理员登录

- **GET**: 渲染登录页 HTML
- **POST**:

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 管理员用户名 (kroos) |
| password | string | 是 | 管理员密码 (123456) |

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "登录成功",
  "redirect": "/dashboard/"
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "用户名或密码错误"}
```

---

#### GET `/dashboard/logout` — 退出后台

- **响应**: 302 重定向到 `/dashboard/login`，清除 `is_admin` Session

---

### 2.2 仪表盘

#### GET `/dashboard/` — 数据可视化面板

- **认证**: admin
- **响应**: HTML 页面 (5 KPI + 6 ECharts 图表 + AI 洞察)

KPI 数据:
- `total_products` (int) — 商品总数
- `total_users` (int) — 注册用户
- `total_orders` (int) — 订单总数
- `pending_count` (int) — 待审批数
- `total_revenue` (float) — 有效营收 (元)

图表数据:
- `category_data` — 分类商品数量 `[[category, count], ...]`
- `brand_sales` — 品牌销量 Top 5 `[[brand, sales], ...]`
- `price_distribution` — 价格区间分布 `[[range, count], ...]`
- `order_status_data` — 订单状态分布 `[[status, count], ...]`
- `monthly_revenue` — 近 6 个月营收 `[[month, revenue], ...]`
- `cat_revenue` — 各分类营收 `[[category, revenue], ...]`

---

### 2.3 用户管理 API

#### GET `/dashboard/api/users` — 用户列表

- **认证**: admin
- **成功响应** (200):
```json
{
  "code": 1,
  "data": [
    {
      "id": 3,
      "name": "demo",
      "email": "demo@test.com",
      "phone": "13800138000",
      "address": "北京市朝阳区",
      "created_at": "2025-06-10 14:30"
    }
  ]
}
```

---

#### POST `/dashboard/api/users/create` — 创建用户

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 用户名，至少 2 位，不可重复 |
| password | string | 是 | 密码，至少 6 位 |
| email | string | 否 | 邮箱 |
| phone | string | 否 | 电话 |
| address | string | 否 | 地址 |

**成功响应** (200):
```json
{"code": 1, "msg": "创建成功"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "用户名至少2位"}
{"code": 0, "msg": "密码至少6位"}
{"code": 0, "msg": "用户名已存在"}
```

---

#### PUT `/dashboard/api/users/<id>` — 更新用户

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 用户 ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 否 | 新用户名 (不可与其他用户重复) |
| password | string | 否 | 新密码 (至少 6 位) |
| email | string | 否 | 邮箱 |
| phone | string | 否 | 电话 |
| address | string | 否 | 地址 |

> 未传字段保持原值

**成功响应** (200):
```json
{"code": 1, "msg": "更新成功"}
```

**错误响应**:
```json
// 200: {"code": 0, "msg": "用户名已存在"}
// 200: {"code": 0, "msg": "用户名至少2位"}
// 200: {"code": 0, "msg": "密码至少6位"}
// 404: (用户不存在)
```

---

#### DELETE `/dashboard/api/users/<id>` — 删除用户

- **认证**: admin

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 用户 ID |

**成功响应** (200):
```json
{"code": 1, "msg": "删除成功"}
```

**错误响应**: 404 (用户不存在)

---

### 2.4 商品管理 API

#### GET `/dashboard/api/products` — 商品列表

- **认证**: admin
- **成功响应** (200):
```json
{
  "code": 1,
  "data": [
    {
      "id": 1,
      "name": "北欧ins风落地花瓶",
      "category": "装饰",
      "brand": "北欧家居",
      "material": "陶瓷",
      "color": "白色",
      "style": "北欧",
      "price": 299.0,
      "original_price": 399.0,
      "description": "...",
      "image": "furniture.png",
      "stock": 50,
      "sales_count": 2103,
      "rating": 4.5,
      "is_featured": true,
      "is_new": false
    }
  ]
}
```

---

#### POST `/dashboard/api/products/create` — 创建商品

- **认证**: admin
- **Content-Type**: `multipart/form-data`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 商品名称 |
| category | string | 是 | 分类 |
| brand | string | 否 | 品牌 |
| material | string | 否 | 材质 |
| color | string | 否 | 颜色 |
| style | string | 否 | 风格 |
| price | float | 否 | 售价 |
| original_price | float | 否 | 原价 |
| description | string | 否 | 描述 |
| stock | int | 否 | 库存，默认 0 |
| is_featured | string | 否 | 是否精选，`"1"` 表示是 |
| is_new | string | 否 | 是否新品，`"1"` 表示是 |
| image | file | 否 | 商品图片 (png/jpg/jpeg/gif/webp, ≤5MB) |

**成功响应** (200):
```json
{"code": 1, "msg": "创建成功"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "名称和分类为必填项"}
{"code": 0, "msg": "图片大小不能超过5MB"}
```

**业务规则**:
- 无图片时默认使用 `furniture.png`
- 上传图片以 `product_{uuid8}.{ext}` 格式存入 `static/img/`

---

#### PUT `/dashboard/api/products/<id>` — 更新商品

- **认证**: admin
- **Content-Type**: `multipart/form-data`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 商品 ID |

**请求参数**: 同创建接口，但所有字段均为可选。未传字段保持原值。

> 注意: `price`、`original_price`、`stock` 手动判断是否传递 (非 "0" 才更新)

**成功响应** (200):
```json
{"code": 1, "msg": "更新成功"}
```

**错误响应**:
```json
// 200: {"code": 0, "msg": "图片大小不能超过5MB"}
// 404: (商品不存在)
```

---

#### DELETE `/dashboard/api/products/<id>` — 删除商品

- **认证**: admin

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 商品 ID |

**成功响应** (200):
```json
{"code": 1, "msg": "删除成功"}
```

**错误响应**: 404 (商品不存在)

---

### 2.5 订单管理 API

#### GET `/dashboard/api/orders` — 订单列表

- **认证**: admin

**查询参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 否 | 搜索 (订单号精确匹配 / 收货人姓名电话模糊) |
| status | string | 否 | 状态筛选: `pending` / `approved` / `rejected` / `shipped` / `delivered` |
| user_id | int | 否 | 按用户 ID 筛选 |
| date_from | string | 否 | 开始日期 `YYYY-MM-DD` |
| date_to | string | 否 | 结束日期 `YYYY-MM-DD` |
| page | int | 否 | 页码，默认 1 (每页 15 条) |

**成功响应** (200):
```json
{
  "code": 1,
  "data": [
    {
      "id": 42,
      "user_id": 2,
      "user_name": "test",
      "total_price": 1280.00,
      "status": "pending",
      "receiver_name": "张三",
      "receiver_phone": "13800138000",
      "receiver_address": "北京市海淀区...",
      "notes": "",
      "reject_reason": "",
      "reviewed_at": "",
      "shipped_at": "",
      "delivered_at": "",
      "created_at": "2025-06-10 15:30",
      "items": [
        {
          "product_name": "北欧ins风落地花瓶",
          "product_image": "furniture.png",
          "product_id": 1,
          "quantity": 2,
          "price": 299.00,
          "subtotal": 598.00
        }
      ]
    }
  ],
  "total": 25,
  "page": 1,
  "per_page": 15,
  "total_pages": 2
}
```

---

#### POST `/dashboard/api/orders/<id>/approve` — 审批通过

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 订单 ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| notes | string | 否 | 审批备注 |

**成功响应** (200):
```json
{"code": 1, "msg": "订单已审批通过"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "只能审批待处理的订单"}
```

**业务影响**:
1. `Order.status` → `approved`
2. `Order.reviewed_at` → 当前时间
3. 扣减对应商品库存 (`stock -= quantity`)
4. 增加对应商品销量 (`sales_count += quantity`)

---

#### POST `/dashboard/api/orders/<id>/reject` — 拒绝订单

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 订单 ID |

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| reason | string | 是 | 拒绝原因 |

**成功响应** (200):
```json
{"code": 1, "msg": "订单已拒绝"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "只能拒绝待处理的订单"}
{"code": 0, "msg": "请填写拒绝原因"}
```

---

#### POST `/dashboard/api/orders/<id>/ship` — 发货

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 订单 ID |

**成功响应** (200):
```json
{"code": 1, "msg": "订单已标记为已发货"}
```

**错误响应** (200):
```json
{"code": 0, "msg": "只能发货已审批的订单"}
```

**业务影响**:
1. `Order.status` → `shipped`
2. `Order.shipped_at` → 当前时间

**前置条件**: `status` 必须为 `approved`

---

#### POST `/dashboard/api/orders/create` — 管理员创建订单

- **认证**: admin
- **Content-Type**: `application/x-www-form-urlencoded`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | int | 是 | 用户 ID |
| receiver_name | string | 是 | 收货人姓名 |
| receiver_phone | string | 是 | 收货人电话 |
| receiver_address | string | 是 | 收货地址 |
| items | string (JSON) | 是 | 商品列表 JSON |

**items 格式**:
```json
[
  {"product_id": 1, "quantity": 2},
  {"product_id": 5, "quantity": 1}
]
```

**成功响应** (200):
```json
{
  "code": 1,
  "msg": "下单成功",
  "order_id": 43
}
```

**错误响应** (200):
```json
{"code": 0, "msg": "请填写完整信息和收货信息"}
{"code": 0, "msg": "用户不存在"}
{"code": 0, "msg": "商品数据格式错误"}
{"code": 0, "msg": "请至少添加一个商品"}
{"code": 0, "msg": "商品 ID=99 不存在"}
{"code": 0, "msg": "商品\"xxx\"库存不足"}
```

**业务规则**:
- 订单创建后状态直接为 `approved`
- 自动扣减库存 (`stock -= quantity`)
- 备注标记为 "管理员直接创建"

---

#### DELETE `/dashboard/api/orders/<id>` — 删除订单

- **认证**: admin

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | int | 订单 ID |

**成功响应** (200):
```json
{"code": 1, "msg": "订单已删除"}
```

**业务影响**:
1. 恢复关联商品的库存
2. 恢复关联商品的销量 (`max(0, sales_count - quantity)`)
3. 级联删除 OrderItem
4. 删除 Order 记录

**错误响应**: 404 (订单不存在)

---

#### GET `/dashboard/api/orders/stats` — 订单统计

- **认证**: admin

**成功响应** (200):
```json
{
  "code": 1,
  "status_data": [
    ["待审批", 3, 4500.00],
    ["已通过", 5, 8900.00],
    ["已拒绝", 1, 299.00],
    ["已发货", 2, 3200.00],
    ["已签收", 8, 15200.00]
  ],
  "monthly_data": [
    ["2025-01", 3, 5600.00],
    ["2025-02", 5, 7800.00],
    ...
  ],
  "category_revenue": [
    ["沙发", 15000.00],
    ["床", 12000.00],
    ...
  ]
}
```

> `status_data[i][0]` — 状态中文名, `[1]` — 订单数, `[2]` — 金额  
> `monthly_data[i][0]` — 月份, `[1]` — 订单数, `[2]` — 金额  
> `category_revenue[i][0]` — 分类, `[1]` — 营收

---

## 3. 通用错误码

所有 JSON 接口通过 `code` 字段区分成功/失败:

| code | 含义 |
|------|------|
| 1 | 成功 |
| 0 | 业务错误 (具体信息见 `msg`) |

HTTP 状态码:
| 状态码 | 含义 |
|--------|------|
| 200 | 正常响应 (含业务错误 JSON) |
| 302 | 重定向 (未登录 / 登出 / 结算页跳转) |
| 404 | 资源不存在 (商品/用户/订单/购物车项) |

---

## 4. 接口路由总览

| # | 方法 | 路径 | 认证 | 说明 |
|---|------|------|------|------|
| 1 | POST | `/register` | 无 | 注册 |
| 2 | POST | `/login` | 无 | 登录 |
| 3 | GET | `/logout` | 无 | 登出 |
| 4 | GET | `/user/<name>` | 无 | 个人中心页 |
| 5 | POST | `/user/update` | Cookie | 更新资料 |
| 6 | GET | `/` | 可选 | 首页 |
| 7 | GET | `/products` | 无 | 商品列表 |
| 8 | GET | `/category/<name>` | 无 | 分类商品 |
| 9 | GET | `/product/<id>` | 无 | 商品详情 |
| 10 | POST | `/product/<id>/rate` | Cookie | 提交评分 |
| 11 | GET | `/product/<id>/rating` | 可选 | 查询评分 |
| 12 | POST | `/search` | 无 | 搜索 |
| 13 | POST | `/cart/add` | Cookie | 加入购物车 |
| 14 | POST | `/cart/update/<id>` | Cookie | 更新数量 |
| 15 | POST | `/cart/remove/<id>` | Cookie | 移除商品 |
| 16 | GET | `/checkout` | Cookie | 结算页 |
| 17 | POST | `/order/create` | Cookie | 创建订单 |
| 18 | GET | `/orders` | Cookie | 我的订单 |
| 19 | GET\|POST | `/dashboard/login` | 无 | 后台登录 |
| 20 | GET | `/dashboard/logout` | 无 | 退出后台 |
| 21 | GET | `/dashboard/` | admin | 仪表盘 |
| 22 | GET | `/dashboard/api/users` | admin | 用户列表 |
| 23 | POST | `/dashboard/api/users/create` | admin | 创建用户 |
| 24 | PUT | `/dashboard/api/users/<id>` | admin | 更新用户 |
| 25 | DELETE | `/dashboard/api/users/<id>` | admin | 删除用户 |
| 26 | GET | `/dashboard/api/products` | admin | 商品列表 |
| 27 | POST | `/dashboard/api/products/create` | admin | 创建商品 |
| 28 | PUT | `/dashboard/api/products/<id>` | admin | 更新商品 |
| 29 | DELETE | `/dashboard/api/products/<id>` | admin | 删除商品 |
| 30 | GET | `/dashboard/api/orders` | admin | 订单列表 |
| 31 | POST | `/dashboard/api/orders/<id>/approve` | admin | 审批通过 |
| 32 | POST | `/dashboard/api/orders/<id>/reject` | admin | 拒绝 |
| 33 | POST | `/dashboard/api/orders/<id>/ship` | admin | 发货 |
| 34 | POST | `/dashboard/api/orders/create` | admin | 创建订单 |
| 35 | DELETE | `/dashboard/api/orders/<id>` | admin | 删除订单 |
| 36 | GET | `/dashboard/api/orders/stats` | admin | 订单统计 |
