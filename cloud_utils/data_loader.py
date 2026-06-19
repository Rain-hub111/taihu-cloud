"""Cloud 数据加载器 — 无 GDAL 依赖，从预计算 .npz 文件读取"""
import os, csv
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'cloud_data')


def load_index_thumb(year, month, index_type='BHI'):
    """加载缩略图指数数据"""
    fname = os.path.join(DATA_DIR, index_type,
                         f'S2_Taihu_{year}_{month:02d}_{index_type}.npz')
    if not os.path.exists(fname):
        return None
    npz = np.load(fname)
    return npz['data'], npz['geotrans'].tolist()


def load_geotrans():
    """获取地理变换信息"""
    fname = os.path.join(DATA_DIR, 'BHI', 'S2_Taihu_2018_01_BHI.npz')
    if not os.path.exists(fname):
        return None
    return np.load(fname)['geotrans'].tolist()


def load_bloom_freq_thumb(year=None):
    """加载水华频次"""
    if year:
        fname = os.path.join(DATA_DIR, 'Bloom_Frequency',
                             f'Bloom_Frequency_{year}.npz')
    else:
        fname = os.path.join(DATA_DIR, 'Bloom_Frequency',
                             'Bloom_Mean_Freq_2018_2025.npz')
    if not os.path.exists(fname):
        return None
    return np.load(fname)['data']


def load_tvdi_thumb():
    """加载 TVDI"""
    fname = os.path.join(DATA_DIR, 'TVDI_Taihu.npz')
    if not os.path.exists(fname):
        return None
    return np.load(fname)['data']


def load_statistics():
    """加载统计数据"""
    fname = os.path.join(DATA_DIR, 'BHI_Statistics_2018_2025.csv')
    if not os.path.exists(fname):
        return None
    rows = []
    with open(fname, 'r', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            rows.append({
                'year': int(row['Year']), 'month': int(row['Month']),
                'mean': float(row['Mean_BHI']), 'max': float(row['Max_BHI']),
                'min': float(row['Min_BHI']), 'bloom_pct': float(row['Bloom_Percent']),
            })
    return rows


def load_all_monthly_stats():
    """返回月度均值矩阵"""
    stats = load_statistics()
    if not stats:
        return None, None
    monthly_mean = np.full((8, 12), np.nan)
    monthly_bloom = np.full((8, 12), np.nan)
    for s in stats:
        monthly_mean[s['year'] - 2018, s['month'] - 1] = s['mean']
        monthly_bloom[s['year'] - 2018, s['month'] - 1] = s['bloom_pct']
    return monthly_mean, monthly_bloom


def load_station_bhi():
    """加载站点数据"""
    fname = os.path.join(DATA_DIR, 'station_validation.csv')
    if not os.path.exists(fname):
        return _default_stations()
    stations = []
    with open(fname, 'r', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            try:
                bhi_v = float(row['遥感BHI']) if row['遥感BHI'] != 'N/A' else np.nan
            except (ValueError, KeyError):
                bhi_v = np.nan
            stations.append({
                'name': row['站点名称'], 'lon': float(row['经度']),
                'lat': float(row['纬度']), 'area': row['区域'],
                'bhi': bhi_v,
                'chla': float(row.get('模拟叶绿素a(ug/L)', 0)),
            })
    return stations


def _default_stations():
    return [
        {'name': '沙渚', 'lon': 120.16, 'lat': 31.35, 'area': '无锡', 'bhi': 0.073, 'chla': 42},
        {'name': '拖山', 'lon': 120.14, 'lat': 31.30, 'area': '无锡', 'bhi': 0.076, 'chla': 45},
        {'name': '椒山', 'lon': 120.05, 'lat': 31.37, 'area': '宜兴', 'bhi': 0.099, 'chla': 58},
        {'name': '兰山嘴', 'lon': 119.98, 'lat': 31.29, 'area': '宜兴', 'bhi': 0.075, 'chla': 43},
        {'name': '大浦口', 'lon': 119.91, 'lat': 31.28, 'area': '宜兴', 'bhi': 0.123, 'chla': 72},
        {'name': '小湾里', 'lon': 120.12, 'lat': 31.42, 'area': '无锡', 'bhi': 0.123, 'chla': 70},
        {'name': '渔洋山', 'lon': 120.43, 'lat': 31.07, 'area': '苏州', 'bhi': -0.014, 'chla': 8},
        {'name': '胥口', 'lon': 120.35, 'lat': 31.18, 'area': '苏州', 'bhi': 0.119, 'chla': 70},
        {'name': '东山', 'lon': 120.35, 'lat': 31.09, 'area': '苏州', 'bhi': 0.085, 'chla': 50},
        {'name': '漫山', 'lon': 120.26, 'lat': 31.23, 'area': '无锡', 'bhi': 0.155, 'chla': 91},
        {'name': '平台山', 'lon': 120.20, 'lat': 31.15, 'area': '苏州', 'bhi': 0.086, 'chla': 51},
        {'name': '小梅山', 'lon': 120.11, 'lat': 30.95, 'area': '湖州', 'bhi': 0.055, 'chla': 32},
        {'name': '新塘', 'lon': 119.94, 'lat': 30.89, 'area': '湖州', 'bhi': np.nan, 'chla': 15},
        {'name': '夹浦', 'lon': 119.96, 'lat': 31.11, 'area': '湖州', 'bhi': 0.066, 'chla': 38},
        {'name': '陈东港', 'lon': 119.88, 'lat': 31.24, 'area': '宜兴', 'bhi': 0.152, 'chla': 90},
    ]


def get_index_params(index_type):
    """返回各指数的显示参数"""
    params = {
        'BHI': {
            'colors': ['#006837', '#1a9850', '#66bd63', '#a6d96a', '#d9ef8b',
                       '#ffffbf', '#fee08b', '#fdae61', '#f46d43', '#d73027', '#a50026'],
            'vmin': -0.05, 'vmax': 0.15, 'label': 'BHI 蓝藻指数', 'bloom_threshold': 0.02,
        },
        'NDCI': {
            'colors': ['#8c510a', '#d8b365', '#f6e8c3', '#f5f5f5', '#c7eae5', '#5ab4ac', '#01665e'],
            'vmin': -0.3, 'vmax': 0.5, 'label': 'NDCI 叶绿素指数', 'bloom_threshold': 0.05,
        },
        'FAI': {
            'colors': ['#2166ac', '#92c5de', '#f7f7f7', '#f4a582', '#b2182b'],
            'vmin': -0.05, 'vmax': 0.05, 'label': 'FAI 浮游藻类指数', 'bloom_threshold': 0.01,
        },
    }
    return params.get(index_type, params['BHI'])


def lonlat_to_pixel(lon, lat, geotrans):
    """经纬度转像素坐标"""
    px = int((lon - geotrans[0]) / geotrans[1])
    py = int((lat - geotrans[3]) / geotrans[5])
    return px, py
