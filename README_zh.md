# 校园活动调度系统

前后端分离的校园活动调度应用，支持场地预定、资源借用、冲突检测、RBAC、JWT 登录、仪表盘统计和高级筛选。

## 技术栈
- 前端：Vue 3、Element Plus、Vue Router、Axios、ECharts
- 后端：Flask、SQLAlchemy（Raw SQL）、PyMySQL
- 认证：flask-jwt-extended（Bearer Token）

## 功能
- 登录/注册（JWT），角色：管理员/教师/学生
- 活动管理：创建、审批、拒绝、取消、重新提交（拒绝或取消后可重提）
- 场地冲突检测，按时间窗口严格校验资源库存
- 资源借用：多资源与数量校验
- 仪表盘：总览、7 日趋势、状态分布、热门场地、实时资源占用
- 高级筛选：关键字、场地、状态、日期范围、仅本人；分页；基于权限的操作显示

## 目录结构
```
backend/           Flask API
frontend/          Vue 3 应用
├─ src
│  ├─ layout       主布局（侧边栏）
│  ├─ router       路由定义
│  ├─ views        页面（登录、仪表盘、事件列表、资产管理）
│  └─ ...          组件/静态资源/样式
README.md          根 Readme（可作为索引）
README_en.md       英文版
README_zh.md       中文版
database_dump.sql  示例库/数据（如有）
generate_data.py   辅助脚本（如有）
install.py         环境/安装脚本（如有）
```

## 环境要求
- Python 3.8+（已在 3.8 验证）
- Node.js 18+
- MySQL（示例库名：finalproject）

## 后端运行
1) 安装依赖
```bash
cd backend
pip install -r requirements.txt
```
2) 配置数据库  
   修改 `app.py`：`DB_URI = 'mysql+pymysql://user:pass@host/finalproject?charset=utf8mb4'`
3) 启动
```bash
python app.py
```
默认地址：http://127.0.0.1:5000

## 前端运行
1) 安装依赖
```bash
cd frontend
npm install
```
2) 启动开发
```bash
npm run dev
```
默认地址：http://127.0.0.1:5173（Vite）

## 关键 API 摘要
- `POST /api/register` 用户注册（带 role）
- `POST /api/login` 获取 `access_token`、`user_info`
- `GET /api/events` 支持过滤：`venue_id`、`status`、`date_start`、`date_end`、`keyword`、`own_only`
- `POST /api/book` 创建活动（JWT，使用 token 中用户 ID）
- `PUT /api/events/:id/approve|reject|cancel|resubmit` 审批/拒绝/取消/重新提交
- `GET /api/resources` 资源列表
- `GET /api/stats` 仪表盘数据（管理员返回 active_users；非管理员返回 upcoming_events）

## 注意
- 确保表结构：`users`(role)、`venues`、`events`(status)、`resources`(total_stock)、`event_resources`
- 资源校验按时间窗口进行，超出库存返回 409
- RBAC 与过滤逻辑在后端统一控制

## License
MIT（可按需修改）
