# Campus Event Scheduler / 校园活动调度系统

> A full-stack campus scheduling app with venue booking, resource borrowing, conflict detection, RBAC, JWT auth, dashboard stats, and advanced filters.  
> 前后端分离的校园活动调度系统，支持场地预定、资源借用、冲突检测、RBAC 权限、JWT 登录、仪表盘统计和高级筛选。

## Tech Stack / 技术栈
- Frontend / 前端：Vue 3 + Element Plus + Vue Router + Axios + ECharts
- Backend / 后端：Flask + SQLAlchemy (Raw SQL) + PyMySQL
- Auth / 认证：flask-jwt-extended (Bearer Token)

## Features / 功能
- Login/Register (JWT), roles: ADMIN / TEACHER / STUDENT  
  登录/注册（JWT），角色：管理员/教师/学生
- Event management: create, approve, reject, cancel, resubmit (after reject/cancel)  
  活动管理：创建、审批、拒绝、取消、重新提交（拒绝或取消后可重提）
- Venue conflict detection; strict resource stock check by time window  
  场地冲突检测；按时间窗口的资源库存严格校验
- Resource borrowing: multiple resources, quantity checks  
  资源借用：多资源与数量校验
- Dashboard stats: overview, 7-day trend, status distribution, popular venues, real-time resource monitor  
  仪表盘：总览、7日趋势、状态分布、热门场地、实时资源占用
- Advanced filters: keyword, venue, status, date range, own-only; pagination; RBAC UI  
  高级筛选：关键字、场地、状态、日期范围、仅本人；分页；前端基于权限的操作显示

## Structure / 目录
```
backend/   Flask API
frontend/  Vue 3 app
```

## Requirements / 环境要求
- Python 3.8+ (validated on 3.8) / 已在 3.8 验证
- Node.js 18+
- MySQL (e.g., DB name: finalproject)

## Backend Setup / 后端运行
1) Install deps / 安装依赖
```bash
cd backend
pip install -r requirements.txt
```
2) Configure DB / 配置数据库  
   Edit `app.py` → `DB_URI = 'mysql+pymysql://user:pass@host/finalproject?charset=utf8mb4'`
3) Run / 启动
```bash
python app.py
```
   Default: `http://127.0.0.1:5000`

## Frontend Setup / 前端运行
1) Install deps / 安装依赖
```bash
cd frontend
npm install
```
2) Run dev / 启动开发
```bash
npm run dev
```
   Default: `http://127.0.0.1:5173` (Vite)

## Key APIs (brief) / 关键 API 摘要
- `POST /api/register` 用户注册（带 role）
- `POST /api/login` 获取 `access_token` 和 `user_info`
- `GET /api/events` 过滤：`venue_id`、`status`、`date_start`、`date_end`、`keyword`、`own_only`
- `POST /api/book` 创建活动（JWT，使用 token 中用户 ID）
- `PUT /api/events/:id/approve|reject|cancel|resubmit` 审批/拒绝/取消/重新提交
- `GET /api/resources` 资源列表
- `GET /api/stats` 仪表盘数据（管理员返回 active_users；非管理员返回 upcoming_events）

## Usage Notes / 使用说明
- 登录后前端会存储 `token` 和 `user_info`，请求自动携带 `Authorization: Bearer <token>`  
- 管理员可审批/拒绝/查看资源；非管理员仅可对自己的活动执行取消、重新提交  
- 过滤表单支持关键字、场地、状态、日期范围、仅本人；前端分页

## DB Notes / 注意
- 确保表结构：`users`(role)、`venues`、`events`(status)、`resources`(total_stock)、`event_resources`
- 资源校验按时间窗口进行，超出库存返回 409
- RBAC 和过滤逻辑在后端统一控制

## License
MIT（可按需修改）
