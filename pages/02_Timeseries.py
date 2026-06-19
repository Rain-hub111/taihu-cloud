"""时间序列分析 — Cloud 版"""
import os, sys
import numpy as np
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from cloud_utils.data_loader import load_all_monthly_stats, load_statistics

st.markdown('## 📈 蓝藻水华时间序列分析')

monthly_mean, monthly_bloom = load_all_monthly_stats()
stats = load_statistics()

if monthly_mean is None:
    st.error('未找到统计数据')
    st.stop()

years = list(range(2018, 2026))
month_labels = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月']

tab1, tab2, tab3 = st.tabs(['📊 年际趋势', '🗓️ 季节变化', '📋 数据表格'])

with tab1:
    st.markdown('### 2018-2025 年蓝藻水华年际变化')

    annual_mean = np.nanmean(monthly_mean, axis=1)
    annual_bloom = np.nanmean(monthly_bloom, axis=1)

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=years, y=annual_mean, mode='lines+markers',
                              name='年均 BHI', line=dict(color='#0891b2', width=3),
                              marker=dict(size=10)))
    fig1.add_trace(go.Bar(x=years, y=annual_bloom, name='水华面积%',
                          marker_color='#f97316', opacity=0.6, yaxis='y2'))
    fig1.update_layout(title='年均 BHI 趋势 + 水华面积占比',
                       xaxis=dict(tickmode='linear', dtick=1),
                       yaxis=dict(title='BHI'),
                       yaxis2=dict(title='水华面积 (%)', overlaying='y', side='right'),
                       height=400, hovermode='x unified')
    st.plotly_chart(fig1, use_container_width=True)

    z = np.polyfit(years, annual_mean, 1)
    trend_dir = '上升' if z[0] > 0 else '下降'
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric('变化趋势', trend_dir, f'{z[0]:.4f}/年')
    with c2:
        st.metric('8年均值', f'{np.mean(annual_mean):.4f}')
    with c3:
        st.metric('最高年份 BHI', f'{np.max(annual_mean):.4f}',
                  str(years[np.argmax(annual_mean)]))

with tab2:
    st.markdown('### 蓝藻水华季节变化特征')

    fig2 = go.Figure(data=go.Heatmap(
        z=monthly_mean.T, x=years, y=month_labels,
        colorscale='RdYlGn_r', zmin=-0.02, zmax=0.12,
        colorbar=dict(title='BHI'),
        hovertemplate='年份: %{x}<br>月份: %{y}<br>BHI: %{z:.4f}<extra></extra>'))
    fig2.update_layout(title='月均 BHI 热力图 (2018-2025)',
                       xaxis=dict(tickmode='linear', dtick=1), height=400)
    st.plotly_chart(fig2, use_container_width=True)

    seasonal_bloom = np.nanmean(monthly_bloom, axis=0)
    fig3 = go.Figure(data=go.Bar(x=month_labels, y=seasonal_bloom,
                                  marker_color='#f97316',
                                  text=[f'{v:.1f}%' for v in seasonal_bloom],
                                  textposition='outside'))
    fig3.update_layout(title='多年平均各月水华面积占比', yaxis_title='水华面积 (%)', height=350)
    st.plotly_chart(fig3, use_container_width=True)
    st.caption('夏季(6-9月)是太湖蓝藻水华高发期，与高温和富营养化条件一致')

with tab3:
    st.markdown('### 逐月统计数据')
    import pandas as pd
    table_data = [{'年份': s['year'], '月份': f"{s['month']:02d}",
                   '均值 BHI': f"{s['mean']:.4f}", '最大 BHI': f"{s['max']:.4f}",
                   '水华面积%': f"{s['bloom_pct']:.1f}"} for s in stats]
    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True, hide_index=True, height=400)
    csv = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button('📥 下载 CSV', csv, 'BHI_statistics_2018_2025.csv', 'text/csv')
