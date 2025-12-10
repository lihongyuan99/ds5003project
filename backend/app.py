from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import create_engine, text
from flask_jwt_extended import (
    JWTManager, create_access_token, get_jwt_identity, jwt_required
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# JWT configuration
app.config['JWT_SECRET_KEY'] = 'replace-with-random-secret-9f2b6c3d'
jwt = JWTManager(app)

# Database connection
DB_URI = 'mysql+pymysql://root:123456@localhost/finalproject?charset=utf8mb4'
engine = create_engine(DB_URI)


@app.route('/')
def hello():
    return "Backend is running!"


def get_user_by_id(user_id):
    with engine.connect() as conn:
        user_sql = text("""
            SELECT user_id, username, real_name, role
            FROM users
            WHERE user_id = :uid
        """)
        row = conn.execute(user_sql, {"uid": user_id}).fetchone()
        if not row:
            return None
        return {
            "user_id": row[0],
            "username": row[1],
            "real_name": row[2],
            "role": row[3],
        }


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    real_name = data.get('real_name')
    role = data.get('role')

    if not all([username, password, real_name, role]):
        return jsonify({"error": "Missing fields"}), 400

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            exists_sql = text("SELECT COUNT(*) FROM users WHERE username = :username")
            exists_count = conn.execute(exists_sql, {"username": username}).scalar()
            if exists_count and exists_count > 0:
                trans.rollback()
                return jsonify({"error": "Username already exists"}), 400

            insert_sql = text("""
                INSERT INTO users (username, password, real_name, role)
                VALUES (:username, :password, :real_name, :role)
            """)
            conn.execute(insert_sql, {
                "username": username,
                "password": generate_password_hash(password),
                "real_name": real_name,
                "role": role
            })
            trans.commit()
            return jsonify({"message": "User registered"}), 201
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')

    if not all([username, password]):
        return jsonify({"error": "Missing fields"}), 400

    with engine.connect() as conn:
        user_sql = text("""
            SELECT user_id, username, password, real_name, role
            FROM users WHERE username = :username
        """)
        result = conn.execute(user_sql, {"username": username}).fetchone()

        if not result:
            return jsonify({"error": "Invalid credentials"}), 401

        user_id, db_username, db_password_hash, real_name, role = result
        if not check_password_hash(db_password_hash, password):
            return jsonify({"error": "Invalid credentials"}), 401

        access_token = create_access_token(identity=user_id)
        user_info = {
            "user_id": user_id,
            "username": db_username,
            "real_name": real_name,
            "role": role
        }
        return jsonify({"access_token": access_token, "user_info": user_info}), 200


@app.route('/api/venues', methods=['GET'])
def get_venues():
    show_all = request.args.get("all")
    with engine.connect() as conn:
        if show_all:
            sql = "SELECT venue_id, name, capacity, type, is_active FROM venues"
        else:
            sql = "SELECT venue_id, name, capacity, type, is_active FROM venues WHERE is_active = 1"
        result = conn.execute(text(sql))
        venues = [dict(zip(result.keys(), row)) for row in result]
    return jsonify(venues)


@app.route('/api/venues', methods=['POST'])
@jwt_required()
def create_venue():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    data = request.json or {}
    name = data.get("name")
    capacity = data.get("capacity")
    vtype = data.get("type")
    is_active = data.get("is_active", 1)
    if not name:
        return jsonify({"error": "Missing name"}), 400

    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO venues (name, capacity, type, is_active)
            VALUES (:name, :capacity, :type, :is_active)
        """), {"name": name, "capacity": capacity, "type": vtype, "is_active": is_active})
    return jsonify({"message": "Venue created"}), 201


@app.route('/api/venues/<int:venue_id>', methods=['PUT'])
@jwt_required()
def update_venue(venue_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    data = request.json or {}
    name = data.get("name")
    capacity = data.get("capacity")
    vtype = data.get("type")
    is_active = data.get("is_active")

    fields = []
    params = {"venue_id": venue_id}
    if name is not None:
        fields.append("name = :name")
        params["name"] = name
    if capacity is not None:
        fields.append("capacity = :capacity")
        params["capacity"] = capacity
    if vtype is not None:
        fields.append("type = :type")
        params["type"] = vtype
    if is_active is not None:
        fields.append("is_active = :is_active")
        params["is_active"] = is_active

    if not fields:
        return jsonify({"error": "No fields to update"}), 400

    with engine.begin() as conn:
        result = conn.execute(text(f"""
            UPDATE venues SET {', '.join(fields)}
            WHERE venue_id = :venue_id
        """), params)
        if result.rowcount == 0:
            return jsonify({"error": "Venue not found"}), 404
    return jsonify({"message": "Venue updated"}), 200


@app.route('/api/venues/<int:venue_id>', methods=['DELETE'])
@jwt_required()
def delete_venue(venue_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    with engine.begin() as conn:
        result = conn.execute(text("DELETE FROM venues WHERE venue_id = :venue_id"), {"venue_id": venue_id})
        if result.rowcount == 0:
            return jsonify({"error": "Venue not found"}), 404
    return jsonify({"message": "Venue deleted"}), 200


@app.route('/api/resources', methods=['GET'])
def get_resources():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT resource_id, name, total_stock FROM resources"))
        resources = [dict(zip(result.keys(), row)) for row in result]
    return jsonify(resources)


@app.route('/api/resources', methods=['POST'])
@jwt_required()
def create_resource():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    data = request.json or {}
    name = data.get("name")
    total_stock = data.get("total_stock")
    if not name or total_stock is None:
        return jsonify({"error": "Missing name or total_stock"}), 400

    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO resources (name, total_stock)
            VALUES (:name, :total_stock)
        """), {"name": name, "total_stock": total_stock})
    return jsonify({"message": "Resource created"}), 201


@app.route('/api/resources/<int:resource_id>', methods=['PUT'])
@jwt_required()
def update_resource(resource_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    data = request.json or {}
    name = data.get("name")
    total_stock = data.get("total_stock")

    fields = []
    params = {"resource_id": resource_id}
    if name is not None:
        fields.append("name = :name")
        params["name"] = name
    if total_stock is not None:
        fields.append("total_stock = :total_stock")
        params["total_stock"] = total_stock

    if not fields:
        return jsonify({"error": "No fields to update"}), 400

    with engine.begin() as conn:
        result = conn.execute(text(f"""
            UPDATE resources SET {', '.join(fields)}
            WHERE resource_id = :resource_id
        """), params)
        if result.rowcount == 0:
            return jsonify({"error": "Resource not found"}), 404
    return jsonify({"message": "Resource updated"}), 200


@app.route('/api/resources/<int:resource_id>', methods=['DELETE'])
@jwt_required()
def delete_resource(resource_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user or user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    with engine.begin() as conn:
        result = conn.execute(text("DELETE FROM resources WHERE resource_id = :resource_id"), {"resource_id": resource_id})
        if result.rowcount == 0:
            return jsonify({"error": "Resource not found"}), 404
    return jsonify({"message": "Resource deleted"}), 200


@app.route('/api/events', methods=['GET'])
@jwt_required()
def get_events():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    venue_id = request.args.get("venue_id")
    status = request.args.get("status")
    date_start = request.args.get("date_start")
    date_end = request.args.get("date_end")
    keyword = request.args.get("keyword")
    own_only = request.args.get("own_only")

    base_sql = """
        SELECT e.event_id, e.title, e.start_time, e.end_time, e.status,
               v.name as venue_name, v.venue_id, u.real_name as organizer, e.user_id
        FROM events e
        JOIN venues v ON e.venue_id = v.venue_id
        JOIN users u ON e.user_id = u.user_id
        WHERE 1=1
    """

    conditions = []
    params = {}

    # RBAC
    if user["role"] == "ADMIN":
        if own_only:
            conditions.append("e.user_id = :uid")
            params["uid"] = current_user_id
    else:
        if own_only:
            conditions.append("e.user_id = :uid")
        else:
            conditions.append("(e.user_id = :uid OR e.status = 'APPROVED')")
        params["uid"] = current_user_id

    if venue_id:
        conditions.append("e.venue_id = :vid")
        params["vid"] = venue_id
    if status:
        conditions.append("e.status = :status")
        params["status"] = status
    if keyword:
        conditions.append("(e.title LIKE :kw OR e.description LIKE :kw)")
        params["kw"] = f"%{keyword}%"
    if date_start and date_end:
        conditions.append("(e.start_time >= :d_start AND e.end_time <= :d_end)")
        params["d_start"] = date_start
        params["d_end"] = date_end

    if conditions:
        base_sql += " AND " + " AND ".join(conditions)

    base_sql += " ORDER BY e.start_time DESC"

    final_sql = text(base_sql)
    print("SQL DEBUG:", final_sql)
    print("PARAMS DEBUG:", params)

    with engine.connect() as conn:
        result = conn.execute(final_sql, params)
        events = []
        for row in result:
            events.append({
                "event_id": row[0],
                "title": row[1],
                "start": str(row[2]),
                "end": str(row[3]),
                "status": row[4],
                "venue": row[5],
                "venue_id": row[6],
                "organizer": row[7],
                "user_id": row[8],
            })
    return jsonify(events)


@app.route('/api/book', methods=['POST'])
@jwt_required()
def book_event():
    data = request.json or {}
    venue_id = data.get('venue_id')
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    title = data.get('title')
    start_str = data.get('start_time')
    end_str = data.get('end_time')
    resources = data.get('resources', []) or []

    if not all([venue_id, title, start_str, end_str]):
        return jsonify({"error": "Missing fields"}), 400
    if not user:
        return jsonify({"error": "User not found"}), 404

    new_status = 'APPROVED' if user["role"] == "ADMIN" else 'PENDING'

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            # conflict detection stays unchanged
            conflict_sql = text("""
                SELECT count(*) FROM events 
                WHERE venue_id = :vid 
                  AND status = 'APPROVED'
                  AND ((start_time < :end) AND (end_time > :start))
            """)
            result = conn.execute(conflict_sql, {
                "vid": venue_id, "start": start_str, "end": end_str
            }).scalar()

            if result > 0:
                trans.rollback()
                return jsonify({"error": "Time Conflict Detected"}), 409
            
            insert_sql = text("""
                INSERT INTO events (user_id, venue_id, title, start_time, end_time, status)
                VALUES (:uid, :vid, :title, :start, :end, :status)
            """)
            conn.execute(insert_sql, {
                "uid": current_user_id, "vid": venue_id,
                "title": title, "start": start_str, "end": end_str, "status": new_status
            })
            event_id = conn.execute(text("SELECT LAST_INSERT_ID()")).scalar()

            if resources:
                for item in resources:
                    rid = item.get("resource_id")
                    qty = item.get("quantity")
                    if not rid or not qty:
                        trans.rollback()
                        return jsonify({"error": "Invalid resource entry"}), 400

                    # Strict inventory check for overlapping approved events
                    stock_sql = text("SELECT total_stock FROM resources WHERE resource_id = :rid")
                    stock = conn.execute(stock_sql, {"rid": rid}).scalar()
                    if stock is None:
                        trans.rollback()
                        return jsonify({"error": f"Resource {rid} not found"}), 400

                    occupied_sql = text("""
                        SELECT COALESCE(SUM(er.quantity), 0)
                        FROM event_resources er
                        JOIN events e ON er.event_id = e.event_id
                        WHERE er.resource_id = :rid
                          AND e.status = 'APPROVED'
                          AND (e.start_time < :req_end AND e.end_time > :req_start)
                    """)
                    occupied = conn.execute(occupied_sql, {
                        "rid": rid,
                        "req_start": start_str,
                        "req_end": end_str,
                    }).scalar() or 0

                    if occupied + qty > stock:
                        trans.rollback()
                        return jsonify(
                            {"error": f"Resource {rid} is out of stock for this time period."}
                        ), 409

                    insert_res_sql = text("""
                        INSERT INTO event_resources (event_id, resource_id, quantity)
                        VALUES (:eid, :rid, :qty)
                    """)
                    conn.execute(insert_res_sql, {"eid": event_id, "rid": rid, "qty": qty})

            trans.commit()
            return jsonify({"message": "Success"}), 201
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500


@app.route('/api/events/<int:event_id>/approve', methods=['PUT'])
@jwt_required()
def approve_event(event_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            update_sql = text("""
                UPDATE events
                SET status = 'APPROVED'
                WHERE event_id = :eid
            """)
            conn.execute(update_sql, {"eid": event_id})
            trans.commit()
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500
    return jsonify({"message": "Event approved"}), 200


@app.route('/api/events/<int:event_id>/reject', methods=['PUT'])
@jwt_required()
def reject_event(event_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            update_sql = text("""
                UPDATE events
                SET status = 'REJECTED'
                WHERE event_id = :eid
            """)
            conn.execute(update_sql, {"eid": event_id})
            trans.commit()
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500
    return jsonify({"message": "Event rejected"}), 200


@app.route('/api/events/<int:event_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_event(event_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            row = conn.execute(text("""
                SELECT user_id FROM events WHERE event_id = :eid
            """), {"eid": event_id}).fetchone()
            if not row:
                trans.rollback()
                return jsonify({"error": "Event not found"}), 404
            owner_id = row[0]
            if user["role"] != "ADMIN" and owner_id != current_user_id:
                trans.rollback()
                return jsonify({"error": "Forbidden"}), 403

            conn.execute(text("""
                UPDATE events SET status = 'CANCELLED'
                WHERE event_id = :eid
            """), {"eid": event_id})
            trans.commit()
            return jsonify({"message": "Cancelled"}), 200
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500


@app.route('/api/events/<int:event_id>/resources', methods=['GET'])
@jwt_required()
def get_event_resources(event_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user["role"] != "ADMIN":
        return jsonify({"error": "Forbidden"}), 403

    with engine.connect() as conn:
        res_sql = text("""
            SELECT r.resource_id, r.name, er.quantity
            FROM event_resources er
            JOIN resources r ON er.resource_id = r.resource_id
            WHERE er.event_id = :eid
        """)
        rows = conn.execute(res_sql, {"eid": event_id}).fetchall()
        resources = []
        for row in rows:
            resources.append({
                "resource_id": row[0],
                "name": row[1],
                "quantity": row[2]
            })
    return jsonify(resources), 200


@app.route('/api/events/<int:event_id>/resubmit', methods=['PUT'])
@jwt_required()
def resubmit_event(event_id):
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.json or {}
    venue_id = data.get('venue_id')
    title = data.get('title')
    start_str = data.get('start_time')
    end_str = data.get('end_time')
    resources = data.get('resources', []) or []

    if not all([venue_id, title, start_str, end_str]):
        return jsonify({"error": "Missing fields"}), 400

    with engine.connect() as conn:
        trans = conn.begin()
        try:
            event_row = conn.execute(text("""
                SELECT user_id, status FROM events WHERE event_id = :eid
            """), {"eid": event_id}).fetchone()
            if not event_row:
                trans.rollback()
                return jsonify({"error": "Event not found"}), 404

            owner_id, current_status = event_row
            if user["role"] != "ADMIN" and owner_id != current_user_id:
                trans.rollback()
                return jsonify({"error": "Forbidden"}), 403
            if current_status not in ("REJECTED", "CANCELLED") and user["role"] != "ADMIN":
                trans.rollback()
                return jsonify({"error": "Only rejected or cancelled events can be resubmitted"}), 400

            # Venue conflict detection excluding current event
            conflict_sql = text("""
                SELECT count(*) FROM events 
                WHERE venue_id = :vid 
                  AND status = 'APPROVED'
                  AND event_id != :eid
                  AND ((start_time < :end) AND (end_time > :start))
            """)
            conflict_count = conn.execute(conflict_sql, {
                "vid": venue_id, "start": start_str, "end": end_str, "eid": event_id
            }).scalar()
            if conflict_count and conflict_count > 0:
                trans.rollback()
                return jsonify({"error": "Time Conflict Detected"}), 409

            new_status = 'APPROVED' if user["role"] == "ADMIN" else 'PENDING'

            update_sql = text("""
                UPDATE events
                SET venue_id = :vid, title = :title, start_time = :start, end_time = :end, status = :status
                WHERE event_id = :eid
            """)
            conn.execute(update_sql, {
                "vid": venue_id, "title": title, "start": start_str, "end": end_str,
                "status": new_status, "eid": event_id
            })

            # Clear existing resource links
            conn.execute(text("DELETE FROM event_resources WHERE event_id = :eid"), {"eid": event_id})

            # Re-attach resources with strict inventory check (excluding this event)
            for item in resources:
                rid = item.get("resource_id")
                qty = item.get("quantity")
                if not rid or not qty:
                    trans.rollback()
                    return jsonify({"error": "Invalid resource entry"}), 400

                stock_sql = text("SELECT total_stock FROM resources WHERE resource_id = :rid")
                stock = conn.execute(stock_sql, {"rid": rid}).scalar()
                if stock is None:
                    trans.rollback()
                    return jsonify({"error": f"Resource {rid} not found"}), 400

                occupied_sql = text("""
                    SELECT COALESCE(SUM(er.quantity), 0)
                    FROM event_resources er
                    JOIN events e ON er.event_id = e.event_id
                    WHERE er.resource_id = :rid
                      AND e.status = 'APPROVED'
                      AND e.event_id != :eid
                      AND (e.start_time < :req_end AND e.end_time > :req_start)
                """)
                occupied = conn.execute(occupied_sql, {
                    "rid": rid,
                    "req_start": start_str,
                    "req_end": end_str,
                    "eid": event_id,
                }).scalar() or 0

                if occupied + qty > stock:
                    trans.rollback()
                    return jsonify(
                        {"error": f"Resource {rid} is out of stock for this time period."}
                    ), 409

                insert_res_sql = text("""
                    INSERT INTO event_resources (event_id, resource_id, quantity)
                    VALUES (:eid, :rid, :qty)
                """)
                conn.execute(insert_res_sql, {"eid": event_id, "rid": rid, "qty": qty})

            trans.commit()
            return jsonify({"message": "Resubmitted"}), 200
        except Exception as e:
            trans.rollback()
            return jsonify({"error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_stats():
    current_user_id = get_jwt_identity()
    user = get_user_by_id(current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    is_admin = user["role"] == "ADMIN"
    params = {"uid": current_user_id} if not is_admin else {}

    def build_where(extra=None):
        parts = []
        if not is_admin:
            parts.append("user_id = :uid")
        if extra:
            parts.append(extra)
        return f"WHERE {' AND '.join(parts)}" if parts else ""

    with engine.connect() as conn:
        # Summary metrics
        total_sql = text(f"SELECT COUNT(*) FROM events {build_where()}")
        total_events = conn.execute(total_sql, params).scalar() or 0

        today_sql = text(f"""
            SELECT COUNT(*) FROM events
            {build_where('DATE(start_time) = CURDATE()')}
        """)
        today_events = conn.execute(today_sql, params).scalar() or 0

        pending_sql = text(f"""
            SELECT COUNT(*) FROM events
            {build_where("status = 'PENDING'")}
        """)
        pending_events = conn.execute(pending_sql, params).scalar() or 0

        if is_admin:
            active_users_sql = text(f"""
                SELECT COUNT(DISTINCT user_id) FROM events {build_where()}
            """)
            active_users = conn.execute(active_users_sql, params).scalar() or 0
            upcoming_events = None
        else:
            upcoming_sql = text("""
                SELECT COUNT(*) FROM events
                WHERE user_id = :uid
                  AND start_time > NOW()
                  AND status = 'APPROVED'
            """)
            upcoming_events = conn.execute(upcoming_sql, params).scalar() or 0
            active_users = None

        # Trend last 7 days
        trend_sql = text(f"""
            SELECT DATE(start_time) as d, COUNT(*) as cnt
            FROM events
            {build_where("DATE(start_time) >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)")}
            GROUP BY DATE(start_time)
            ORDER BY d
        """)
        trend_rows = conn.execute(trend_sql, params).fetchall()
        trend_map = {row[0].strftime("%Y-%m-%d"): row[1] for row in trend_rows} if trend_rows else {}
        today = datetime.utcnow().date()
        dates = []
        counts = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            key = day.strftime("%Y-%m-%d")
            dates.append(key)
            counts.append(int(trend_map.get(key, 0)))

        # Status pie
        status_sql = text(f"""
            SELECT status, COUNT(*) 
            FROM events
            {build_where()}
            GROUP BY status
        """)
        status_rows = conn.execute(status_sql, params).fetchall()
        status_pie = [{"name": row[0], "value": row[1]} for row in status_rows] if status_rows else []

        # Top venues bar
        venues_sql = text(f"""
            SELECT v.name, COUNT(*) as cnt
            FROM events e
            JOIN venues v ON e.venue_id = v.venue_id
            {build_where().replace('WHERE', 'WHERE e.') if build_where() else ""}
            GROUP BY v.name
            ORDER BY cnt DESC
            LIMIT 5
        """)
        venue_rows = conn.execute(venues_sql, params).fetchall()
        top_names = [row[0] for row in venue_rows] if venue_rows else []
        top_counts = [row[1] for row in venue_rows] if venue_rows else []

        # Resource monitor (current usage)
        resource_sql = text(f"""
            SELECT
                r.name,
                r.total_stock,
                COALESCE(SUM(
                    CASE
                        WHEN e.status = 'APPROVED'
                             AND NOW() BETWEEN e.start_time AND e.end_time
                    THEN er.quantity ELSE 0 END
                ), 0) AS in_use
            FROM resources r
            LEFT JOIN event_resources er ON r.resource_id = er.resource_id
            LEFT JOIN events e ON er.event_id = e.event_id
            GROUP BY r.resource_id, r.name, r.total_stock
        """)
        resource_rows = conn.execute(resource_sql, params).fetchall()
        resource_monitor = []
        for row in resource_rows:
            in_use = row[2] or 0
            total = row[1] or 0
            resource_monitor.append({
                "name": row[0],
                "total": total,
                "in_use": in_use,
                "remaining": total - in_use
            })

    return jsonify({
        "summary": {
            "total_events": total_events,
            "today_events": today_events,
            "pending_events": pending_events,
            **({"active_users": active_users} if is_admin else {"upcoming_events": upcoming_events}),
        },
        "trend_7_days": {
            "dates": dates,
            "counts": counts,
        },
        "status_pie": status_pie,
        "top_venues_bar": {
            "names": top_names,
            "counts": top_counts,
        },
        "resource_monitor": resource_monitor
    }), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)
