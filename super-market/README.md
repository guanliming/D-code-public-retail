# 超市收银管理系统

## 项目结构

```
super-market/
├── backend/          # Python Flask 后端
│   ├── app.py        # 主入口
│   ├── config.py     # 配置
│   ├── models.py     # 数据模型
│   ├── routes_auth.py      # 认证接口
│   ├── routes_products.py  # 商品管理接口
│   ├── routes_stock.py     # 进销存接口
│   ├── routes_cashier.py   # 收银/交易接口
│   └── requirements.txt
├── frontend/         # Electron + Vue 3 前端
│   ├── electron/     # Electron 主进程
│   ├── src/          # Vue 3 源码
│   └── package.json
└── start.bat         # Windows 一键启动
```

## 快速开始

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd backend
python app.py
```

后端运行在 http://127.0.0.1:5000

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动前端（开发模式）

```bash
cd frontend
npm run dev
```

前端运行在 http://localhost:5173

### 5. 启动 Electron（可选）

```bash
cd frontend
npm run electron:dev
```

## 一键启动（Windows）

双击 `start.bat` 即可同时启动前后端。

## 默认账号

| 角色   | 用户名 | 密码      |
|--------|--------|-----------|
| 管理员 | admin  | admin123  |

## 功能说明

### 收银员功能
- **收银台**：扫码枪/手动输入条码，自动识别商品，计算总价，一键结算
- **交易记录**：查看本人的交易历史

### 管理员功能（额外）
- **商品管理**：添加/导入/编辑/删除商品，支持 Excel 批量导入
- **进销存管理**：进货入库（自动换算单位），出入库记录
- **经营概况**：今日/本周/本月/累计收入统计，7日趋势图

## 商品导入格式（Excel/CSV）

| 条形码 | 商品名称 | 分类 | 进货单位 | 销售单位 | 换算比例 | 进货价 | 售价 | 库存 | 最低库存 |
|--------|---------|------|---------|---------|---------|--------|------|------|---------|
| 6901234567890 | 可口可乐 | 饮料 | 箱 | 瓶 | 24 | 48.00 | 3.00 | 120 | 20 |

## 技术栈

- 前端: Vue 3 + Element Plus + Pinia + Vue Router + Electron
- 后端: Python Flask + SQLAlchemy + SQLite + JWT
- 数据库: SQLite（零配置，文件存储）
