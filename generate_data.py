import random
from faker import Faker
from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

# ================= 配置区域 =================
DB_USER = 'root'
DB_PASSWORD = '123456'  # <--- 请修改这里
DB_HOST = 'localhost'
DB_NAME = 'finalproject'            # <--- 请确认数据库名
# ===========================================

# 初始化 Faker (使用中文数据)
fake = Faker('zh_CN')

# 数据库连接
DB_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4'
engine = create_engine(DB_URI)

def generate_users(conn, count=50):
    print(f"正在生成 {count} 个用户...")
    roles = ['STUDENT', 'TEACHER']
    # 默认密码 '123456' 的哈希值 (为了生成速度，只算一次)
    default_pw_hash = generate_password_hash('123456')
    
    users = []
    # 保证有几个管理员
    users.append({'username': 'admin', 'password': default_pw_hash, 'real_name': '超级管理员', 'role': 'ADMIN'})
    users.append({'username': 'admin2', 'password': default_pw_hash, 'real_name': '教务处长', 'role': 'ADMIN'})

    for i in range(count):
        profile = fake.profile()
        users.append({
            'username': profile['username'] + str(random.randint(100, 999)), # 防止重复
            'password': default_pw_hash,
            'real_name': fake.name(),
            'role': random.choice(roles)
        })
    
    # 批量插入
    sql = text("""
        INSERT IGNORE INTO users (username, password, real_name, role) 
        VALUES (:username, :password, :real_name, :role)
    """)
    conn.execute(sql, users)
    print("✅ 用户生成完毕")

def generate_venues(conn):
    print("正在生成场地...")
    venues = [
        {'name': '第一教学楼-101', 'capacity': 50, 'type': 'Classroom', 'location': '一教1层'},
        {'name': '第一教学楼-202', 'capacity': 100, 'type': 'Classroom', 'location': '一教2层'},
        {'name': '计算机实验中心-A', 'capacity': 60, 'type': 'Lab', 'location': '实验楼A区'},
        {'name': '物理实验室-B', 'capacity': 40, 'type': 'Lab', 'location': '实验楼B区'},
        {'name': '学术报告厅', 'capacity': 500, 'type': 'Auditorium', 'location': '图书馆旁'},
        {'name': '学生活动中心', 'capacity': 200, 'type': 'Activity Center', 'location': '体育馆2楼'},
        {'name': '阶梯教室-305', 'capacity': 150, 'type': 'Classroom', 'location': '三教3层'},
        {'name': '小型会议室', 'capacity': 20, 'type': 'Meeting Room', 'location': '行政楼'},
    ]
    # 使用 IGNORE 避免重复插入报错
    sql = text("""
        INSERT IGNORE INTO venues (name, capacity, type, location) 
        VALUES (:name, :capacity, :type, :location)
    """)
    conn.execute(sql, venues)
    print("✅ 场地生成完毕")

def generate_resources(conn):
    print("正在生成资源...")
    resources = [
        {'name': '无线麦克风', 'total_stock': 20},
        {'name': '便携式投影仪', 'total_stock': 10},
        {'name': '音响套装', 'total_stock': 5},
        {'name': '讲台笔记本电脑', 'total_stock': 15},
        {'name': '活动折叠椅', 'total_stock': 100},
    ]
    sql = text("""
        INSERT IGNORE INTO resources (name, total_stock) 
        VALUES (:name, :total_stock)
    """)
    conn.execute(sql, resources)
    print("✅ 资源生成完毕")

def generate_events(conn, count=200):
    print(f"正在生成 {count} 条活动记录 (包含历史和未来数据)...")
    
    # 先获取现有的 ID
    user_ids = [row[0] for row in conn.execute(text("SELECT user_id FROM users"))]
    venue_ids = [row[0] for row in conn.execute(text("SELECT venue_id FROM venues"))]
    resource_ids = [row[0] for row in conn.execute(text("SELECT resource_id FROM resources"))]

    if not user_ids or not venue_ids:
        print("❌ 错误：缺少用户或场地数据，无法生成活动")
        return

    statuses = ['APPROVED', 'PENDING', 'REJECTED', 'CANCELLED']
    # 权重：让 APPROVED 最多，方便看数据
    status_weights = [0.6, 0.2, 0.1, 0.1] 

    events_data = []
    
    for _ in range(count):
        # 随机时间：过去30天 到 未来30天
        start_time = fake.date_time_between(start_date='-30d', end_date='+30d')
        # 活动时长 1-4 小时
        duration = random.randint(1, 4)
        end_time = start_time + timedelta(hours=duration)
        
        # 必须把 datetime 转字符串，防止某些驱动报错
        start_str = start_time.strftime('%Y-%m-%d %H:%M:%S')
        end_str = end_time.strftime('%Y-%m-%d %H:%M:%S')

        event_status = random.choices(statuses, weights=status_weights)[0]

        # 插入 Event
        # 注意：这里我们为了速度，不进行严格的“冲突检测”，
        # 只是为了填充 Dashboard 的统计数据。
        # 如果你想测试冲突检测，请去前端手动操作。
        insert_event_sql = text("""
            INSERT INTO events (user_id, venue_id, title, description, start_time, end_time, status)
            VALUES (:uid, :vid, :title, :desc, :start, :end, :status)
        """)
        
        # 执行插入并获取 ID (LAST_INSERT_ID)
        result = conn.execute(insert_event_sql, {
            'uid': random.choice(user_ids),
            'vid': random.choice(venue_ids),
            'title': fake.sentence(nb_words=4).replace('.', ''), # 生成类似 "关于人工智能的研究探讨"
            'desc': fake.text(),
            'start': start_str,
            'end': end_str,
            'status': event_status
        })
        
        # 获取刚插入的 event_id
        # SQLAlchemy 的 result.lastrowid 在某些 MySQL 驱动下可用，或者用 SELECT LAST_INSERT_ID()
        event_id = result.lastrowid
        if not event_id:
             # 兼容性写法
             event_id = conn.execute(text("SELECT LAST_INSERT_ID()")).scalar()

        # 随机借用资源 (30% 的概率借资源)
        if random.random() < 0.3 and resource_ids and event_status == 'APPROVED':
            # 随机借 1-2 种设备
            borrow_list = random.sample(resource_ids, k=random.randint(1, 2))
            for rid in borrow_list:
                conn.execute(text("""
                    INSERT INTO event_resources (event_id, resource_id, quantity)
                    VALUES (:eid, :rid, :qty)
                """), {'eid': event_id, 'rid': rid, 'qty': random.randint(1, 5)})

    print("✅ 活动数据生成完毕")

if __name__ == '__main__':
    with engine.begin() as conn: # 自动开启事务和提交
        # 可选：如果你想先清空旧数据，把下面这行注释去掉
        # conn.execute(text("DELETE FROM event_resources; DELETE FROM events; DELETE FROM users WHERE role != 'ADMIN';"))
        
        generate_users(conn)
        generate_venues(conn)
        generate_resources(conn)
        generate_events(conn)
        print("\n🎉 所有测试数据已成功注入数据库！")