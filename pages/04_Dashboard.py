"""预警仪表盘 — Cloud 版"""
import os, sys
import numpy as np
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from cloud_utils.data_loader import (load_station_bhi, load_all_monthly_stats,
                                      load_statistics, load_tvdi_thumb)
from cloud_utils.colors import get_warning_level, WARNING_COLORS, WARNING_LABELS

st.markdown('## ⚠️ 蓝藻水华预警仪表盘')

stations = load_station_bhi()
monthly_mean, monthly_bloom = load_all_monthly_stats()

if monthly_mean is None:
    st.error('未找到统计数据')
    st.stop()

annual_mean = np.nanmean(monthly_mean, axis=1)
years = list(range(2018, 2026))
z = np.polyfit(years, annual_mean, 1)

# 关键指标
st.markdown('### 📊 关键指标 (2018-2025)')
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric('8年均 BHI', f'{np.mean(annual_mean):.4f}',
              delta=f'{z[0]:+.4f}/年', delta_color='inverse')
with c2:
    st.metric('最高年均 BHI', f'{np.max(annual_mean):.4f}',
              f'{years[np.argmax(annual_mean)]} 年')
with c3:
    st.metric('历史最高水华面积', f'{np.nanmax(monthly_bloom):.1f}%')
with c4:
    trend_str = '↑ 上升' if z[0] > 0 else '↓ 下降'
    severity = '⚠️ 需关注' if z[0] > 0.001 else '✓ 平稳'
    st.metric('趋势方向', trend_str, severity)
with c5:
    tvdi = load_tvdi_thumb()
    if tvdi is not None:
        tvdi_v = tvdi[np.isfinite(tvdi) & (tvdi >= 0) & (tvdi <= 1)]
        dry_pct = np.sum(tvdi_v > 0.7) / len(tvdi_v) * 100
        st.metric('干旱面积占比', f'{dry_pct:.1f}%')
    else:
        st.metric('干旱面积占比', 'N/A')

st.markdown('---')

# 站点预警卡片
st.markdown('### 🏭 太湖水质监测站点实时预警')
if stations:
    level_counts = {'safe': 0, 'mild': 0, 'moderate': 0, 'severe': 0}
    for s in stations:
        bhi = s.get('bhi', np.nan)
        level, _ = get_warning_level(bhi if np.isfinite(bhi) else 0.01)
        level_counts[level] += 1

    cols = st.columns(4)
    emojis = {'safe': ('🟢', '#dcfce7'), 'mild': ('🟡', '#fef9c3'),
              'moderate': ('🟠', '#ffedd5'), 'severe': ('🔴', '#fce4ec')}
    for i, (level, cnt) in enumerate(level_counts.items()):
        emoji, bg = emojis[level]
        with cols[i]:
            st.markdown(f"""
            <div style='background:{bg};padding:1rem;border-radius:8px;text-align:center'>
            <span style='font-size:2rem'>{emoji}</span><br/>
            <b style='font-size:1.5rem'>{cnt}</b><br/>{WARNING_LABELS[level]}
            </div>
            """, unsafe_allow_html=True)

st.markdown('---')

# 站点卡片
if stations:
    cols_per_row = 5
    for row_start in range(0, len(stations), cols_per_row):
        cols = st.columns(cols_per_row)
        for i, col in enumerate(cols):
            idx = row_start + i
            if idx >= len(stations):
                break
            s = stations[idx]
            bhi = s.get('bhi', np.nan)
            level, color = get_warning_level(bhi if np.isfinite(bhi) else 0.01)
            bhi_str = f'{bhi:.4f}' if np.isfinite(bhi) else '无数据'
            with col:
                st.markdown(f"""
                <div style='border-left:4px solid {color}; padding:0.8rem;
                            border-radius:0 8px 8px 0; background:#fff;
                            box-shadow:0 1px 3px rgba(0,0,0,0.1); margin-bottom:0.5rem'>
                <b>{s['name']}</b> <span style='color:#666;font-size:0.8rem'>{s.get('area','')}</span><br/>
                <span style='font-size:1.2rem;font-weight:700'>{bhi_str}</span>
                <span style='background:{color};color:white;padding:1px 6px;
                             border-radius:4px;font-size:0.75rem;margin-left:5px'>
                    {WARNING_LABELS[level]}</span>
                </div>
                """, unsafe_allow_html=True)

st.markdown('---')

# 月度预警图表
st.markdown('### 📈 月度预警变化')
col_yr, _ = st.columns([1, 3])
with col_yr:
    selected_year = st.selectbox('选择年份', years, index=len(years) - 1, key='dashboard_year')

col_chart1, col_chart2 = st.columns(2)
month_labels = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月']

with col_chart1:
    yr_idx = selected_year - 2018
    bhi_year = monthly_mean[yr_idx]
    colors_bar = [get_warning_level(v if np.isfinite(v) else 0.01)[1] for v in bhi_year]

    fig1 = go.Figure(data=go.Bar(
        x=month_labels, y=bhi_year, marker_color=colors_bar,
        text=[f'{v:.3f}' if np.isfinite(v) else 'N/A' for v in bhi_year],
        textposition='outside',
    ))
    fig1.add_hline(y=0.02, line_dash='dash', line_color='orange', annotation_text='轻度预警线')
    fig1.add_hline(y=0.05, line_dash='dash', line_color='red', annotation_text='重度预警线')
    fig1.update_layout(title=f'{selected_year} 年月均 BHI 变化', yaxis_title='BHI', height=350)
    st.plotly_chart(fig1, use_container_width=True)

with col_chart2:
    years_arr = np.array(years)
    safe = np.sum(monthly_mean <= 0.02, axis=1)
    mild = np.sum((monthly_mean > 0.02) & (monthly_mean <= 0.03), axis=1)
    mod = np.sum((monthly_mean > 0.03) & (monthly_mean <= 0.05), axis=1)
    severe = np.sum(monthly_mean > 0.05, axis=1)

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(name='安全 (BHI≤0.02)', x=years_arr, y=safe, marker_color='#22c55e'))
    fig2.add_trace(go.Bar(name='轻度 (0.02<BHI≤0.03)', x=years_arr, y=mild, marker_color='#eab308'))
    fig2.add_trace(go.Bar(name='中度 (0.03<BHI≤0.05)', x=years_arr, y=mod, marker_color='#f97316'))
    fig2.add_trace(go.Bar(name='重度 (BHI>0.05)', x=years_arr, y=severe, marker_color='#ef4444'))
    fig2.update_layout(title='各年预警等级月份数', barmode='stack', height=350,
                       xaxis=dict(tickmode='linear', dtick=1), yaxis_title='月份数')
    st.plotly_chart(fig2, use_container_width=True)

# 报告下载
st.markdown('---')
st.markdown('### 📥 预警报告')
report_text = f"""========================================
  太湖蓝藻水华遥感监测预警报告
========================================

一、监测概况
  研究区域：太湖流域 (119.8E-120.6E, 30.9N-31.6N)
  监测站点：{len(stations)} 个
  时间范围：2018-2025 年（共 8 年，96 个月）

二、关键指标
  8年均 BHI：{np.mean(annual_mean):.4f}
  趋势：{'上升' if z[0] > 0 else '下降'} ({z[0]:.4f}/年)
  历史最高水华面积：{np.nanmax(monthly_bloom):.1f}%
  水华高发期：每年 5-10 月

三、各站点当前预警状态
"""
for s in stations:
    bhi = s.get('bhi', np.nan)
    level, _ = get_warning_level(bhi if np.isfinite(bhi) else 0.01)
    bhi_s = f'{bhi:.4f}' if np.isfinite(bhi) else '无数据'
    report_text += f"  {s['name']:6s} ({s.get('area',''):4s}) BHI={bhi_s}  等级={WARNING_LABELS[level]}\n"

report_text += """
四、结论与建议
  1. 太湖蓝藻水华呈现明显季节性，夏季为高发期
  2. 西北部湖区（宜兴、无锡沿岸）水华风险最高
  3. 建议加强夏季蓝藻巡查和水质监测
"""
st.download_button('📥 下载预警报告 (TXT)', report_text.encode('utf-8'),
                   'Taihu_early_warning_report.txt', 'text/plain')
