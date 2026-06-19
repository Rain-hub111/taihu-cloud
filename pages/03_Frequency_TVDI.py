"""水华频次 + TVDI — Cloud 版（Plotly 热力图）"""
import os, sys
import numpy as np
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from cloud_utils.data_loader import (load_bloom_freq_thumb, load_tvdi_thumb,
                                      load_index_thumb, load_all_monthly_stats)
from cloud_utils.colors import TVDI_COLORS, FREQ_COLORS

FREQ_COLORS_FULL = ['#ffffff', '#deebf7', '#c6dbef', '#9ecae1', '#6baed6',
                    '#4292c6', '#2171b5', '#08519c', '#08306b']

st.markdown('## 🔥 水华频次 + 干旱指数')

tab1, tab2, tab3 = st.tabs(['📍 水华频次', '🌡️ TVDI 干旱', '📊 统计分析'])

with tab1:
    year_sel = st.selectbox('年份', ['多年平均'] + list(range(2018, 2026)), key='freq_year')
    year = None if year_sel == '多年平均' else int(year_sel)
    freq = load_bloom_freq_thumb(year)

    if freq is None:
        st.warning('水华频次数据不可用')
    else:
        freq_clean = np.where(np.isfinite(freq) & (freq >= 0), freq, np.nan)
        st.caption('鼠标悬停查看任意位置的年水华爆发次数（0-12 月/年）')

        colors_hex = [[i / (len(FREQ_COLORS_FULL) - 1), c]
                      for i, c in enumerate(FREQ_COLORS_FULL)]
        fig = go.Figure()
        fig.add_trace(go.Heatmap(
            z=freq_clean, zmin=0, zmax=12, colorscale=colors_hex,
            hovertemplate='<b>水华频次</b>: %{z:.1f} 月/年<br>列: %{x} | 行: %{y}<extra></extra>',
            name='频次',
            colorbar=dict(title=dict(text='月/年', font=dict(size=12)),
                          thickness=15, len=0.75, tickvals=[0, 3, 6, 9, 12]),
        ))
        fig.update_layout(
            title=f'水华爆发频次 ({year_sel})',
            xaxis=dict(title='像素列', scaleanchor='y', scaleratio=1, showgrid=False),
            yaxis=dict(title='像素行', autorange='reversed', showgrid=False),
            height=600, margin=dict(l=40, r=40, t=60, b=40), hovermode='closest',
        )
        st.plotly_chart(fig, use_container_width=True)

        valid = freq_clean[~np.isnan(freq_clean)]
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric('平均爆发月数', f'{np.mean(valid):.1f}')
        with c2:
            st.metric('最高频次', f'{np.max(valid):.0f} 月/年')
        with c3:
            st.metric('高频区(≥6月)占比',
                     f'{np.sum(valid >= 6) / len(valid) * 100:.1f}%' if len(valid) > 0 else 'N/A')

with tab2:
    tvdi = load_tvdi_thumb()
    if tvdi is None:
        st.warning('TVDI 数据不可用')
    else:
        tvdi_clean = np.where(np.isfinite(tvdi) & (tvdi >= 0) & (tvdi <= 1), tvdi, np.nan)
        st.caption('鼠标悬停查看任意位置的 TVDI 值（0=湿润，1=干旱）')

        tvdi_colors_hex = [[i / (len(TVDI_COLORS) - 1), c]
                           for i, c in enumerate(TVDI_COLORS)]
        fig = go.Figure()
        fig.add_trace(go.Heatmap(
            z=tvdi_clean, zmin=0, zmax=1, colorscale=tvdi_colors_hex,
            hovertemplate='<b>TVDI</b>: %{z:.3f}<br>列: %{x} | 行: %{y}<extra></extra>',
            name='TVDI',
            colorbar=dict(title=dict(text='TVDI', font=dict(size=12)), thickness=15, len=0.75),
        ))
        fig.update_layout(
            title='TVDI 温度植被干旱指数',
            xaxis=dict(title='像素列', scaleanchor='y', scaleratio=1, showgrid=False),
            yaxis=dict(title='像素行', autorange='reversed', showgrid=False),
            height=600, margin=dict(l=40, r=40, t=60, b=40), hovermode='closest',
        )
        st.plotly_chart(fig, use_container_width=True)

        valid = tvdi_clean[~np.isnan(tvdi_clean)]
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric('TVDI 均值', f'{np.mean(valid):.3f}' if len(valid) > 0 else 'N/A')
        with c2:
            dry = np.sum(valid > 0.7) / len(valid) * 100 if len(valid) > 0 else 0
            st.metric('干旱区 (TVDI>0.7)', f'{dry:.1f}%')
        with c3:
            wet = np.sum(valid < 0.3) / len(valid) * 100 if len(valid) > 0 else 0
            st.metric('湿润区 (TVDI<0.3)', f'{wet:.1f}%')

with tab3:
    st.markdown('### 水华频次年变化 + 相关性')
    monthly_mean, monthly_bloom = load_all_monthly_stats()
    if monthly_bloom is not None:
        annual_bloom = np.nanmean(monthly_bloom, axis=1)
        years = list(range(2018, 2026))
        z = np.polyfit(years, annual_bloom, 1)

        fig = go.Figure()
        fig.add_trace(go.Bar(x=years, y=annual_bloom, marker_color='#f97316',
                             text=[f'{v:.1f}%' for v in annual_bloom],
                             textposition='outside', name='水华面积%'))
        fig.add_trace(go.Scatter(x=years, y=np.polyval(z, years), mode='lines',
                                 name=f'趋势 ({z[0]:.2f}/年)',
                                 line=dict(color='#d62728', width=2)))
        fig.update_layout(title='逐年度水华爆发面积占比', yaxis_title='水华面积 (%)',
                          height=350, xaxis=dict(tickmode='linear', dtick=1))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('---')
    st.markdown('### TVDI vs 遥感指数 相关性')
    corr_index = st.selectbox('选择指数', ['BHI', 'NDCI', 'FAI'], key='corr_index')
    index_data = load_index_thumb(2020, 7, corr_index)
    tvdi_data = load_tvdi_thumb()

    if index_data and tvdi_data is not None:
        idx_arr = index_data[0]
        tvdi = tvdi_data
        min_h = min(idx_arr.shape[0], tvdi.shape[0])
        min_w = min(idx_arr.shape[1], tvdi.shape[1])
        sub_idx = idx_arr[:min_h, :min_w]
        sub_tvdi = tvdi[:min_h, :min_w]
        valid = (np.isfinite(sub_idx) & np.isfinite(sub_tvdi) &
                 (np.abs(sub_idx) < 5) & (sub_tvdi >= 0))

        if np.sum(valid) > 50:
            idx_v, tvdi_v = sub_idx[valid], sub_tvdi[valid]
            corr = np.corrcoef(idx_v, tvdi_v)[0, 1]
            sample_n = min(5000, len(idx_v))
            rng = np.random.default_rng(42)
            idx_sample = rng.choice(len(idx_v), sample_n, replace=False)
            z2 = np.polyfit(tvdi_v, idx_v, 1)

            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=tvdi_v[idx_sample], y=idx_v[idx_sample], mode='markers',
                marker=dict(size=3, opacity=0.4, color=idx_v[idx_sample],
                            colorscale='RdYlGn_r', colorbar=dict(title=corr_index)),
                name='像元',
                hovertemplate=f'TVDI: %{{{{x}}:.3f}}<br>{corr_index}: %{{{{y}}:.4f}}'))
            x_line = np.linspace(tvdi_v.min(), tvdi_v.max(), 100)
            fig2.add_trace(go.Scatter(x=x_line, y=np.polyval(z2, x_line),
                                      mode='lines', name=f'r={corr:.3f}',
                                      line=dict(color='red', width=2)))
            fig2.update_layout(title=f'TVDI vs {corr_index} (r={corr:.3f})',
                               xaxis_title='TVDI', yaxis_title=corr_index, height=400)
            st.plotly_chart(fig2, use_container_width=True)

            if abs(corr) > 0.3:
                direction = '正' if corr > 0 else '负'
                st.info(f'TVDI 与 {corr_index} 呈**{direction}相关** (r={corr:.3f})')
            else:
                st.info(f'TVDI 与 {corr_index} 相关性较弱 (r={corr:.3f})')
        else:
            st.warning('有效像元不足')
