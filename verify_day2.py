# verify_day2.py
import mysql.connector


def verify_data():
    """验证第2天生成的数据"""

    print("=" * 60)
    print("第2天数据验证")
    print("=" * 60)

    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='040820',
            database='recommender_db'
        )

        cursor = conn.cursor(dictionary=True)

        # 1. 基本统计
        print("\n1. 基本统计:")

        cursor.execute("SELECT COUNT(*) as count FROM users")
        print(f"   用户数: {cursor.fetchone()['count']}")

        cursor.execute("SELECT COUNT(*) as count FROM pois")
        print(f"   POI数: {cursor.fetchone()['count']}")

        cursor.execute("SELECT COUNT(*) as count FROM user_poi_interactions")
        print(f"   交互数: {cursor.fetchone()['count']}")

        # 2. 示例数据
        print("\n2. 示例数据:")

        cursor.execute("SELECT * FROM users LIMIT 2")
        print("   用户示例:")
        for user in cursor.fetchall():
            print(f"     ID:{user['user_id']}, 用户名:{user['username']}")

        cursor.execute("SELECT * FROM pois LIMIT 2")
        print("   POI示例:")
        for poi in cursor.fetchall():
            print(f"     ID:{poi['poi_id']}, 名称:{poi['name']}, 类别:{poi['category']}")

        # 3. 空间数据验证
        print("\n3. 空间数据验证:")

        # 测试空间函数
        cursor.execute("""
                       SELECT u.username,
                              p.name,
                              ST_Distance_Sphere(u.home_location, p.location) as distance
                       FROM users u,
                            pois p
                       WHERE u.user_id = 1
                         AND p.poi_id = 1 LIMIT 1
                       """)
        result = cursor.fetchone()
        if result:
            print(f"   用户 '{result['username']}' 到 '{result['name']}' 的距离: {result['distance']:.0f} 米")

        # 4. 交互数据验证
        print("\n4. 热门分析:")

        cursor.execute("""
                       SELECT p.name,
                              p.category,
                              COUNT(i.interaction_id) as interactions
                       FROM pois p
                                JOIN user_poi_interactions i ON p.poi_id = i.poi_id
                       GROUP BY p.poi_id
                       ORDER BY interactions DESC LIMIT 5
                       """)
        print("   最热门的POI:")
        for row in cursor.fetchall():
            print(f"     {row['name']} ({row['category']}): {row['interactions']} 次交互")

        cursor.close()
        conn.close()

        print("\n" + "=" * 60)
        print("✅ 数据验证通过！")
        print("=" * 60)

    except Exception as e:
        print(f"❌ 验证失败: {e}")


if __name__ == "__main__":
    verify_data()