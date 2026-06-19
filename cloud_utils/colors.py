"""配色方案定义"""

# BHI 蓝藻指数配色 — 绿→黄→红
BHI_COLORS = ['#006837', '#1a9850', '#66bd63', '#a6d96a', '#d9ef8b',
              '#ffffbf', '#fee08b', '#fdae61', '#f46d43', '#d73027', '#a50026']

# 水华频次配色 — 白→蓝→深蓝
FREQ_COLORS = ['#ffffff', '#c6dbef', '#6baed6', '#2171b5', '#08306b']

# TVDI 配色 — 蓝→白→棕
TVDI_COLORS = ['#0571b0', '#92c5de', '#f7f7f7', '#f4a582', '#ca0020']

# NDCI 配色 — 棕→白→绿
NDCI_COLORS = ['#8c510a', '#d8b365', '#f6e8c3', '#f5f5f5', '#c7eae5', '#5ab4ac', '#01665e']

# 预警等级
WARNING_COLORS = {
    'safe':     '#2ca02c',  # 绿
    'mild':     '#ffd700',  # 黄
    'moderate': '#ff7f0e',  # 橙
    'severe':   '#d62728',  # 红
}
WARNING_LABELS = {
    'safe': '安全', 'mild': '轻度', 'moderate': '中度', 'severe': '重度'
}


def get_warning_level(bhi):
    """根据 BHI 值返回预警等级"""
    if bhi > 0.05:
        return 'severe', WARNING_COLORS['severe']
    elif bhi > 0.03:
        return 'moderate', WARNING_COLORS['moderate']
    elif bhi > 0.02:
        return 'mild', WARNING_COLORS['mild']
    else:
        return 'safe', WARNING_COLORS['safe']
