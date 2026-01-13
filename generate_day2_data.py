# generate_day2_data.py
import mysql.connector
import random
import json
from datetime import datetime, timedelta
import time


def generate_test_data():
    """生成第2天需要的测试数据"""

    print("=" * 60)
    print("生成测试数据")
    print("=" * 60)

    try:
        # 连接数据库
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='040820',  # 你的密码
            database='recommender_db'
        )

        cursor = conn.cursor()
        print("✅ 已连接到数据库")

        # 1. 清空现有数据（可选）
        clear = input("是否清空现有数据？(y/n, 建议选n): ").lower()
        if clear == 'y':
            cursor.execute("DELETE FROM user_poi_interactions")
            cursor.execute("DELETE FROM pois")
            cursor.execute("DELETE FROM users")
            print("✅ 已清空现有数据")

        # 2. 生成用户数据
        print("\n生成用户数据...")
        users = []
        for i in range(100):  # 100个用户
            username = f"user{i + 1:03d}"
            age = random.randint(18, 60)
            gender = random.choice(['M', 'F', 'O'])

            # 地理位置（北京范围内） - 注意：latitude是纬度，longitude是经度
            # 北京纬度范围：39.7-40.1，经度范围：116.2-116.6
            latitude = 39.9 + random.uniform(-0.2, 0.2)  # 纬度：y轴，范围-90到90
            longitude = 116.4 + random.uniform(-0.2, 0.2)  # 经度：x轴，范围-180到180

            work_latitude = latitude + random.uniform(-0.05, 0.05)
            work_longitude = longitude + random.uniform(-0.05, 0.05)

            # 偏好类别
            categories = ['餐厅', '咖啡', '商场', '电影院', '公园', '超市']
            preferred = random.sample(categories, random.randint(2, 4))

            users.append((
                username, age, gender,
                latitude, longitude,
                work_latitude, work_longitude,
                json.dumps(preferred, ensure_ascii=False),
                json.dumps({"status": "active"}, ensure_ascii=False)
            ))

        # 批量插入用户
        insert_user_sql = """
                          INSERT INTO users
                          (username, age, gender, home_location, work_location, preferred_categories, profile)
                          VALUES (%s, %s, %s, ST_GeomFromText(%s, 4326), ST_GeomFromText(%s, 4326), %s, %s) \
                          """

        user_count = 0
        for user in users:
            username, age, gender, lat, lng, work_lat, work_lng, preferred, profile = user

            # 根据错误信息，MySQL似乎期望 POINT(纬度 经度) 而不是 POINT(经度 纬度)
            # 所以交换lat和lng的顺序
            home_point = f"POINT({lat} {lng})"  # lat是纬度，lng是经度
            work_point = f"POINT({work_lat} {work_lng})"

            cursor.execute(insert_user_sql,
                           (username, age, gender, home_point, work_point, preferred, profile))
            user_count += 1

        conn.commit()
        print(f"✅ 已插入 {user_count} 个用户")

        # 3. 生成POI数据
        print("\n生成POI数据...")
        poi_categories = {
            '餐厅': ['中餐', '西餐', '快餐', '火锅', '烧烤'],
            '咖啡': ['咖啡馆', '奶茶店', '甜品店'],
            '商场': ['购物中心', '百货商场', '商业街'],
            '电影院': ['电影院', '剧院'],
            '公园': ['公园', '广场', '绿地'],
            '超市': ['超市', '便利店', '菜市场']
        }

        pois = []
        poi_id = 1
        for category, subcategories in poi_categories.items():
            for _ in range(30):  # 每个类别30个POI
                name = f"{category}{poi_id}"
                subcategory = random.choice(subcategories)

                # 地理位置 - 北京范围内
                latitude = 39.9 + random.uniform(-0.25, 0.25)  # 纬度
                longitude = 116.4 + random.uniform(-0.25, 0.25)  # 经度

                # 其他属性
                address = f"北京市{random.choice(['朝阳区', '海淀区', '东城区', '西城区'])}某地"
                city = "北京市"
                price_level = random.randint(1, 4)
                rating = round(random.uniform(3.0, 5.0), 1)
                popularity = round(random.random(), 3)

                # 营业时间
                opening_hours = {}
                days = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
                for day in days:
                    open_hour = random.randint(8, 10)
                    close_hour = random.randint(20, 24)
                    opening_hours[day] = [f"{open_hour:02d}:00-{close_hour:02d}:00"]

                # 特征
                features = {
                    "wifi": random.choice([True, False]),
                    "parking": random.choice([True, False]),
                    "takeout": random.choice([True, False]),
                    "reservation": random.choice([True, False])
                }

                pois.append((
                    name, category, subcategory,
                    latitude, longitude,
                    address, city,
                    price_level, rating, popularity,
                    json.dumps(opening_hours, ensure_ascii=False),
                    json.dumps(features, ensure_ascii=False)
                ))
                poi_id += 1

        # 批量插入POI
        insert_poi_sql = """
                         INSERT INTO pois
                         (name, category, subcategory, location, address, city,
                          price_level, rating, popularity_score, opening_hours, features)
                         VALUES (%s, %s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s, %s, %s) \
                         """

        poi_count = 0
        for poi in pois:
            name, category, subcategory, lat, lng, address, city, price_level, rating, popularity, opening_hours, features = poi

            # 交换lat和lng的顺序
            location_point = f"POINT({lat} {lng})"

            cursor.execute(insert_poi_sql,
                           (name, category, subcategory, location_point,
                            address, city, price_level, rating, popularity,
                            opening_hours, features))
            poi_count += 1

        conn.commit()
        print(f"✅ 已插入 {poi_count} 个POI")

        # 4. 生成交互数据
        print("\n生成交互数据...")

        # 获取用户和POI的ID
        cursor.execute("SELECT user_id FROM users")
        user_ids = [row[0] for row in cursor.fetchall()]

        # 关键修改：交换ST_X和ST_Y的顺序
        # ST_X返回的是纬度，ST_Y返回的是经度（根据之前的错误判断）
        cursor.execute("SELECT poi_id, ST_Y(location) as poi_lng, ST_X(location) as poi_lat FROM pois")
        poi_data = cursor.fetchall()

        interactions = []
        interaction_types = ['view', 'click', 'purchase', 'collect', 'share']
        type_weights = [0.5, 0.3, 0.1, 0.05, 0.05]  # 权重

        for _ in range(5000):  # 5000条交互
            user_id = random.choice(user_ids)
            poi_id, poi_lng, poi_lat = random.choice(poi_data)
            interaction_type = random.choices(interaction_types, weights=type_weights)[0]

            # 交互时间（过去30天内）
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            interaction_time = datetime.now() - timedelta(
                days=days_ago, hours=hours_ago, minutes=minutes_ago
            )

            # 位置（可能在POI附近）
            latitude = poi_lat + random.uniform(-0.01, 0.01)  # 纬度
            longitude = poi_lng + random.uniform(-0.01, 0.01)  # 经度

            hour = interaction_time.hour
            day_of_week = interaction_time.weekday()

            # 停留时间
            if interaction_type == 'view':
                duration = random.randint(5, 30)
            elif interaction_type == 'click':
                duration = random.randint(10, 60)
            elif interaction_type == 'purchase':
                duration = random.randint(60, 300)
            else:
                duration = random.randint(3, 20)

            weather = random.choice(['晴', '多云', '雨', '阴'])
            device = random.choice(['mobile', 'desktop', 'tablet'])
            session = f"sess_{random.randint(1000, 9999)}"

            interactions.append((
                user_id, poi_id, interaction_type, interaction_time,
                latitude, longitude, hour, day_of_week, duration, weather, device, session
            ))

        # 批量插入交互
        insert_interaction_sql = """
                                 INSERT INTO user_poi_interactions
                                 (user_id, poi_id, interaction_type, interaction_time,
                                  location, hour_of_day, day_of_week, duration_seconds,
                                  weather, device_type, session_id)
                                 VALUES (%s, %s, %s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s, %s) \
                                 """

        interaction_count = 0
        batch_size = 1000

        for i, interaction in enumerate(interactions):
            user_id, poi_id, inter_type, inter_time, lat, lng, hour, day, duration, weather, device, session = interaction

            # 根据之前的经验，需要交换lat和lng的顺序
            location_point = f"POINT({lat} {lng})"

            cursor.execute(insert_interaction_sql,
                           (user_id, poi_id, inter_type, inter_time,
                            location_point, hour, day, duration, weather, device, session))
            interaction_count += 1

            # 每1000条提交一次
            if i % batch_size == 0:
                conn.commit()
                print(f"  已插入 {i} 条交互...")

        conn.commit()
        print(f"✅ 已插入 {interaction_count} 条交互")

        # 5. 显示统计
        print("\n" + "=" * 60)
        print("数据统计:")
        print("=" * 60)

        cursor.execute("SELECT COUNT(*) FROM users")
        print(f"用户数: {cursor.fetchone()[0]}")

        cursor.execute("SELECT COUNT(*) FROM pois")
        print(f"POI数: {cursor.fetchone()[0]}")

        cursor.execute("SELECT COUNT(*) FROM user_poi_interactions")
        print(f"交互数: {cursor.fetchone()[0]}")

        cursor.execute("""
                       SELECT category, COUNT(*) as count
                       FROM pois
                       GROUP BY category
                       ORDER BY count DESC
                       """)
        print("\nPOI类别分布:")
        for row in cursor.fetchall():
            print(f"  {row[0]}: {row[1]} 个")

        cursor.execute("""
                       SELECT interaction_type, COUNT(*) as count
                       FROM user_poi_interactions
                       GROUP BY interaction_type
                       ORDER BY count DESC
                       """)
        print("\n交互类型分布:")
        for row in cursor.fetchall():
            print(f"  {row[0]}: {row[1]} 次")

        cursor.close()
        conn.close()

        print("\n" + "=" * 60)
        print("✅ 测试数据生成完成！")
        print("=" * 60)

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    generate_test_data()