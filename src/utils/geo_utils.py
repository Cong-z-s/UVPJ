from geopy.distance import geodesic


class LocationUtils:
    @staticmethod
    def calculate_distance(loc1, loc2):
        """计算两个地理位置的距离"""
        return geodesic(loc1, loc2).km

    @staticmethod
    def get_nearby_pois(center_location, radius_km, all_pois):
        """获取半径内的兴趣点"""
        pass