-- ============================================================
-- 雅居家居 (Yaju Furniture) — MySQL 建库建表 + 种子数据
-- 数据库: furniture   编码: utf8mb4
-- 数据库连接信息请在本地 .env 文件中配置，不要写入版本库。
-- ============================================================

CREATE DATABASE IF NOT EXISTS `furniture`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `furniture`;

-- ============================================================
-- 1. 用户表
-- ============================================================
DROP TABLE IF EXISTS `review`;
DROP TABLE IF EXISTS `order_item`;
DROP TABLE IF EXISTS `cart_item`;
DROP TABLE IF EXISTS `order`;
DROP TABLE IF EXISTS `user`;
DROP TABLE IF EXISTS `furniture`;

CREATE TABLE `furniture` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `name`          VARCHAR(200)    NOT NULL COMMENT '商品名称',
    `category`      VARCHAR(50)     NOT NULL COMMENT '分类',
    `brand`         VARCHAR(100)    DEFAULT '' COMMENT '品牌',
    `material`      VARCHAR(100)    DEFAULT '' COMMENT '材质',
    `color`         VARCHAR(50)     DEFAULT '' COMMENT '颜色',
    `style`         VARCHAR(50)     DEFAULT '' COMMENT '风格',
    `price`         DOUBLE          DEFAULT 0 COMMENT '售价',
    `original_price` DOUBLE         DEFAULT 0 COMMENT '原价',
    `description`   TEXT            COMMENT '商品描述',
    `image`         VARCHAR(200)    DEFAULT 'furniture.png' COMMENT '商品图片',
    `stock`         INT             DEFAULT 0 COMMENT '库存',
    `sales_count`   INT             DEFAULT 0 COMMENT '销量',
    `rating`        DOUBLE          DEFAULT 5.0 COMMENT '评分',
    `is_featured`   TINYINT(1)      DEFAULT 0 COMMENT '首页推荐',
    `is_new`        TINYINT(1)      DEFAULT 0 COMMENT '新品标签',
    `created_at`    DATETIME        DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家具商品表';

CREATE TABLE `user` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `name`          VARCHAR(100)    NOT NULL UNIQUE COMMENT '用户名',
    `password`      VARCHAR(100)    NOT NULL COMMENT '密码',
    `email`         VARCHAR(100)    DEFAULT '' COMMENT '邮箱',
    `phone`         VARCHAR(20)     DEFAULT '' COMMENT '电话',
    `address`       VARCHAR(250)    DEFAULT '' COMMENT '地址',
    `created_at`    DATETIME        DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

CREATE TABLE `cart_item` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`       INT             NOT NULL COMMENT '用户ID',
    `product_id`    INT             NOT NULL COMMENT '商品ID',
    `quantity`      INT             DEFAULT 1 COMMENT '数量',
    `added_at`      DATETIME        DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
    FOREIGN KEY (`user_id`)    REFERENCES `user`(`id`)      ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `furniture`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='购物车表';

CREATE TABLE `order` (
    `id`                INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`           INT             NOT NULL COMMENT '用户ID',
    `total_price`       DOUBLE          DEFAULT 0 COMMENT '订单总价',
    `status`            VARCHAR(20)     DEFAULT 'pending' COMMENT '状态: pending/approved/rejected/shipped/delivered',
    `receiver_name`     VARCHAR(100)    DEFAULT '' COMMENT '收货人',
    `receiver_phone`    VARCHAR(20)     DEFAULT '' COMMENT '收货电话',
    `receiver_address`  VARCHAR(250)    DEFAULT '' COMMENT '收货地址',
    `notes`             VARCHAR(500)    DEFAULT '' COMMENT '管理员备注',
    `reject_reason`     VARCHAR(500)    DEFAULT '' COMMENT '拒绝原因',
    `reviewed_at`       DATETIME        COMMENT '审批时间',
    `shipped_at`        DATETIME        COMMENT '发货时间',
    `delivered_at`      DATETIME        COMMENT '签收时间',
    `created_at`        DATETIME        DEFAULT CURRENT_TIMESTAMP COMMENT '下单时间',
    FOREIGN KEY (`user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单表';

CREATE TABLE `order_item` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `order_id`      INT             NOT NULL COMMENT '订单ID',
    `product_id`    INT             NOT NULL COMMENT '商品ID',
    `product_name`  VARCHAR(200)    DEFAULT '' COMMENT '商品快照名称',
    `product_image` VARCHAR(200)    DEFAULT '' COMMENT '商品快照图片',
    `quantity`      INT             DEFAULT 1 COMMENT '数量',
    `price`         DOUBLE          DEFAULT 0 COMMENT '单价',
    FOREIGN KEY (`order_id`)   REFERENCES `order`(`id`)     ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `furniture`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单明细表';

CREATE TABLE `review` (
    `id`            INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`       INT             NOT NULL COMMENT '用户ID',
    `product_id`    INT             NOT NULL COMMENT '商品ID',
    `score`         INT             NOT NULL COMMENT '评分1-5',
    `created_at`    DATETIME        DEFAULT CURRENT_TIMESTAMP COMMENT '评分时间',
    UNIQUE KEY `uq_user_product` (`user_id`, `product_id`),
    FOREIGN KEY (`user_id`)    REFERENCES `user`(`id`)      ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `furniture`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户评分表';

-- ============================================================
-- 种子数据：20 件家具商品
-- ============================================================
INSERT INTO `furniture` (`name`, `category`, `brand`, `material`, `color`, `style`, `price`, `original_price`, `stock`, `is_featured`, `is_new`, `rating`, `sales_count`, `description`, `image`) VALUES
('北欧简约三人沙发', '沙发', '宜家', '棉麻+实木', '浅灰', '北欧', 2999, 4599, 50, 1, 1, 4.8, 320, '采用进口实木框架与高密度回弹海绵，棉麻面料透气舒适。简约北欧设计，百搭各种家居风格。三人位尺寸：210cm×85cm×75cm，承重可达300kg。', 'furniture.png'),
('轻奢真皮单人沙发', '沙发', '全友', '头层牛皮+不锈钢', '深棕', '轻奢', 1899, 2899, 30, 1, 0, 4.6, 185, '头层牛皮包裹，触感细腻柔软。高弹海绵座垫搭配独立弹簧包，坐感舒适不塌陷。不锈钢脚架稳固耐用，适合书房、卧室一角。', 'furniture.png'),
('美式复古真皮沙发组合', '沙发', '林氏木业', '头层牛皮+实木', '复古棕', '美式', 5299, 7599, 15, 1, 0, 4.9, 420, '经典美式拉扣设计，复古铆钉装饰。全套含三人位+贵妃榻，总长320cm。高密度海绵+独立袋装弹簧，久坐不累。', 'furniture.png'),
('现代简约双人床1.8米', '床', '全友', '实木+高密度板', '白色', '现代', 2599, 3899, 40, 1, 1, 4.7, 510, '1.8米×2米大床，采用E1级环保板材，实木排骨架承重稳固。简约白色搭配自然木纹，适合现代风格卧室。床头带USB充电口与感应灯带。', 'furniture.png'),
('实木中式双人床1.5米', '床', '源氏木语', '北美白橡木', '原木色', '中式', 3899, 5599, 20, 1, 0, 4.9, 290, '100%北美进口白橡木打造，榫卯结构牢固耐用。1.5米×2米尺寸，床头带储物暗格。环保木蜡油涂装，零甲醛无异味。', 'furniture.png'),
('意式极简真皮双人床', '床', '慕思', '牛皮+实木', '深灰', '意式', 6599, 8999, 10, 0, 1, 4.8, 150, '意大利设计风格，靠背采用优质牛皮软包，床架为进口落叶松木。1.8米×2米，齐边设计节省空间。静音排骨架承重500kg。', 'furniture.png'),
('实木伸缩折叠餐桌', '餐桌', '源氏木语', '橡胶木', '胡桃色', '日式', 1699, 2599, 35, 1, 1, 4.6, 600, '1.2米可伸缩至1.6米，满足2-8人用餐需求。橡胶木实木桌面，圆角设计安全防撞。折叠收纳仅1.2米，小户型必备。', 'furniture.png'),
('现代岩板餐桌组合', '餐桌', '顾家家居', '岩板+碳素钢', '白色', '现代', 2299, 3499, 25, 0, 1, 4.7, 380, '1.4米×0.8米岩板桌面，耐高温、耐刮擦、易清洁。碳素钢框架稳固承重，搭配4把皮质餐椅，一套搞定餐厅。', 'furniture.png'),
('人体工学办公椅', '椅子', '网易严选', '网布+尼龙', '黑色', '现代', 1299, 1999, 60, 1, 0, 4.8, 1200, '4D可调扶手+135°后仰+头枕+腰靠，人体工学设计保护脊椎。透气网布座垫，久坐不闷热。承重150kg，质保5年。', 'furniture.png'),
('北欧实木餐椅4把装', '椅子', '宜家', '白蜡木', '原木色', '北欧', 899, 1299, 45, 0, 1, 4.5, 750, '白蜡木实木框架，承重稳固。弧形靠背贴合人体曲线，久坐也舒适。4把装性价比高，适合餐桌搭配。', 'furniture.png'),
('现代简约电视柜组合', '柜子', '林氏木业', '密度板+钢化玻璃', '黑白色', '现代', 1499, 2199, 30, 0, 0, 4.4, 440, '2米长电视柜+边柜组合。隐藏式走线设计，多分区收纳遥控器、机顶盒等。钢化玻璃台面美观耐用，环保板材安全健康。', 'furniture.png'),
('北欧实木六斗柜', '柜子', '源氏木语', '白橡木', '原木色', '北欧', 2199, 3299, 20, 1, 0, 4.7, 330, '纯实木六斗柜，六大抽屉分类收纳衣物、杂物。圆角打磨安全不伤手，实木滑轨推拉顺滑。尺寸：80cm×45cm×105cm。', 'furniture.png'),
('现代简约L型电脑桌', '书桌', '网易严选', '密度板+钢架', '黑胡桃色', '现代', 899, 1399, 55, 0, 1, 4.5, 680, 'L型转角设计，充分利用角落空间。1.4米×1.2米宽敞桌面，带主机托架和键盘托盘。钢架结构稳固不摇晃。', 'furniture.png'),
('实木升降学习桌', '书桌', '护童', '实木+钢材', '蓝色', '现代', 1599, 2499, 35, 0, 0, 4.8, 520, '手摇升降52-76cm，3-18岁都能用。实木桌面环保无甲醛，可倾斜0-50°满足读写画需求。带隐藏式阅读架和抽屉。', 'furniture.png'),
('现代简约落地灯', '灯具', '宜家', '金属+布艺', '米白色', '现代', 399, 599, 80, 0, 1, 4.3, 950, '简约落地灯，布艺灯罩透光柔和。脚踏开关方便控制，放在沙发旁或床头都很实用。高度160cm，适用E27灯泡。', 'furniture.png'),
('北欧分子吊灯', '灯具', '雷士', '铝材+亚克力', '金色', '北欧', 599, 899, 40, 1, 0, 4.6, 420, '7头分子灯设计，线条感十足。金色铝材灯体搭配乳白亚克力灯罩，三色变光。适合餐厅、客厅，装饰效果一流。', 'furniture.png'),
('现代简约挂画三件套', '装饰', '生活家', '油画布+PS框', '多色', '现代', 199, 399, 100, 0, 1, 4.2, 1500, '北欧绿植主题三联画，30×40cm×3幅。高清微喷工艺色彩鲜艳不褪色，PS环保画框轻便安全。无痕钉无损安装。', 'furniture.png'),
('北欧ins风落地花瓶', '装饰', '生活家', '陶瓷', '莫兰迪绿', '北欧', 129, 199, 120, 0, 1, 4.4, 2100, '莫兰迪色调手工陶瓷花瓶，高度40cm。磨砂质感表面，简约大气。适合搭配干花、仿真花装饰客厅玄关。', 'furniture.png'),
('日式实木茶几分体', '柜子', '源氏木语', '白橡木', '原木色', '日式', 1299, 1899, 25, 0, 0, 4.5, 280, '一大一小分体式茶几，可组合可分开使用。白橡木实木打造，燕尾榫结构。大茶几110cm×55cm，小茶几55cm×55cm。', 'furniture.png'),
('意式轻奢梳妆台', '书桌', '顾家家居', '实木+绒布+金属', '脏粉', '意式', 1799, 2699, 20, 1, 0, 4.7, 350, '意式轻奢风格，脏粉色绒布面板搭配金色金属腿。LED化妆镜三色变光，多格抽屉分类收纳化妆品。尺寸：80cm×45cm×130cm。', 'furniture.png');

-- ============================================================
-- 种子数据：2 个测试用户
-- ============================================================
INSERT INTO `user` (`name`, `password`, `email`, `phone`, `address`) VALUES
('kroos', '123456', 'admin@yaju.com', '400-888-9999', '杭州市西湖区文三路555号'),
('test', '123456', 'test@example.com', '13800138000', '北京市朝阳区三里屯街道100号'),
('demo', '123456', 'demo@example.com', '13900139000', '上海市浦东新区陆家嘴金融中心');
