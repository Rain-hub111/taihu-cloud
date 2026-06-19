"""监测地图 — Cloud 版（Plotly 热力图，悬停查询数值）"""
import os, sys
import numpy as np
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from cloud_utils.data_loader import load_index_thumb, get_index_params, lonlat_to_pixel, load_geotrans
from cloud_utils.colors import get_warning_level

MONITORING_STATIONS = [
    ('沙渚', 120.16, 31.35), ('拖山', 120.14, 31.30),
    ('椒山', 120.05, 31.37), ('大浦口', 119.91, 31.28),
    ('漫山', 120.26, 31.23), ('平台山', 120.20, 31.15),
    ('胥口', 120.35, 31.18), ('小梅山', 120.11, 30.95),
    ('兰山嘴', 119.98, 31.29), ('小湾里', 120.12, 31.42),
    ('渔洋山', 120.43, 31.07), ('东山', 120.35, 31.09),
    ('新塘', 119.94, 30.89), ('夹浦', 119.96, 31.11),
    ('陈东港', 119.88, 31.24),
]


@st.cache_data(ttl=3600, show_spinner=False)
def load_data(year, month, index_type):
    data = load_index_thumb(year, month, index_type)
    if data is None:
        return None
    data_arr, gt = data
    params = get_index_params(index_type)
    mask = np.isfinite(data_arr) & (data_arr > params['vmin']) & (data_arr < params['vmax'])
    data_clean = np.where(mask, data_arr, np.nan)
    return data_clean, gt, params


st.markdown('## 🗺️ 蓝藻水华遥感监测地图')

col1, col2, col3 = st.columns(3)
with col1:
    year = st.selectbox('年份', list(range(2018, 2026)), index=7)
with col2:
    month = st.selectbox('月份', list(range(1, 13)), index=6)
with col3:
    index_type = st.selectbox('指数类型', ['BHI', 'NDCI', 'FAI'])

result = load_data(year, month, index_type)

if result is None:
    st.warning(f'{year}年{month}月 的 {index_type} 数据不存在，请换其他时间')
    import glob as _glob
    available = _glob.glob(os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'cloud_data', index_type, f'S2_Taihu_{year}_*.npz'))
    if available:
        months_avail = sorted([int(f.split('_')[-2]) for f in available])
        st.info(f'{year}年 {index_type} 可用月份：{", ".join(f"{m:02d}" for m in months_avail)}')
else:
    data_arr, gt, params = result
    h, w = data_arr.shape

    st.caption(f'鼠标悬停查看任意位置的 {index_type} 数值 | 滚轮缩放 | 拖拽平移')

    # 站点
    station_x, station_y, station_text = [], [], []
    for name, lon, lat in MONITORING_STATIONS:
        px, py = lonlat_to_pixel(lon, lat, gt)
        if 0 <= px < w and 0 <= py < h:
            station_x.append(px)
            station_y.append(py)
            station_text.append(name)

    # 热力图
    colors_hex = [[i / (len(params['colors']) - 1), c]
                  for i, c in enumerate(params['colors'])]

    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=data_arr, zmin=params['vmin'], zmax=params['vmax'],
        colorscale=colors_hex,
        hovertemplate=f'<b>{index_type}</b>: %{{z:.4f}}<br>列: %{{x}} | 行: %{{y}}<extra></extra>',
        name=index_type,
        colorbar=dict(title=dict(text=index_type, font=dict(size=12)), thickness=15, len=0.75),
    ))

    if station_x:
        station_vals = [data_arr[sy, sx] if np.isfinite(data_arr[sy, sx]) else None
                        for sx, sy in zip(station_x, station_y)]
        fig.add_trace(go.Scatter(
            x=station_x, y=station_y, mode='markers+text',
            marker=dict(size=10, color='white', line=dict(color='black', width=2)),
            text=station_text, textposition='top center',
            textfont=dict(size=10, color='black'),
            customdata=station_vals,
            hovertemplate=f'<b>%{{text}}</b><br>{index_type}: %{{customdata:.4f}}<extra></extra>',
            name='监测站点',
        ))

    fig.update_layout(
        title=f'{year}年{month}月 {params["label"]}',
        xaxis=dict(title='像素列', scaleanchor='y', scaleratio=1, showgrid=False),
        yaxis=dict(title='像素行', autorange='reversed', showgrid=False),
        height=600, margin=dict(l=40, r=40, t=60, b=40), hovermode='closest',
    )
    st.plotly_chart(fig, use_container_width=True)

    # 图例
    st.markdown(f"""
    <div style='display:flex;align-items:center;justify-content:center;gap:8px;font-size:0.85rem'>
    {index_type}:
    <span style='background:{params["colors"][0]};color:white;padding:2px 6px;border-radius:3px'>低</span>
    → <span style='background:{params["colors"][len(params["colors"])//2]};padding:2px 6px'>中</span>
    → <span style='background:{params["colors"][-1]};color:white;padding:2px 6px'>高</span>
    <span style='color:#666;margin-left:8px'>({params["vmin"]} ~ {params["vmax"]})</span>
    <span style='color:#888;margin-left:12px'>💡 悬停任意位置查看数值</span>
    </div>
    """, unsafe_allow_html=True)

    # 统计
    valid = data_arr[np.isfinite(data_arr)]
    bloom_pct = np.sum(valid > params['bloom_threshold']) / len(valid) * 100 if len(valid) > 0 else 0
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric(f'均值 {index_type}', f'{np.nanmean(valid):.4f}')
    with c2:
        st.metric(f'最大 {index_type}', f'{np.nanmax(valid):.4f}')
    with c3:
        st.metric('水华面积占比', f'{bloom_pct:.1f}%')
    with c4:
        level, _ = get_warning_level(np.nanmean(valid))
        labels = {'safe': '🟢 安全', 'mild': '🟡 轻度', 'moderate': '🟠 中度', 'severe': '🔴 重度'}
        st.metric('预警等级', labels.get(level, '未知'))
