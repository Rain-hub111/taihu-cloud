"""
太湖蓝藻水华遥感监测预警系统 — Cloud 版本
Streamlit Cloud 部署，全天候交互访问
"""
import sys, os
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title='太湖蓝藻水华监测预警系统',
    page_icon='🌊',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem; font-weight: 700;
        background: linear-gradient(135deg, #0c4a6e, #0369a1, #0891b2);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .sub-header { color: #64748b; font-size: 1rem; }
    .stApp { background-color: #f8fafc; }
</style>
""", unsafe_allow_html=True)


def main():
    with st.sidebar:
        st.image('https://img.icons8.com/fluency/96/water.png', width=64)
        st.markdown('## 🌊 太湖监测')
        st.markdown('---')
        st.markdown('**📊 数据范围**')
        st.markdown('- 时间：2018-2025 年')
        st.markdown('- 卫星：Sentinel-2 + MODIS + Landsat')
        st.markdown('- 指数：BHI / NDCI / FAI / TVDI')
        st.markdown('---')
        st.markdown('**🔬 分析方法**')
        st.markdown('- 最大值合成 (MVC)')
        st.markdown('- ESTARFM 时空融合')
        st.markdown('- S-G 滤波时序重建')
        st.markdown('- 随机森林 LST 降尺度')
        st.markdown('---')
        st.caption('© 2026 遥感课程设计 | Cloud 版')

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown('<p class="main-header">太湖蓝藻水华遥感监测预警系统</p>',
                    unsafe_allow_html=True)
        st.markdown('<p class="sub-header">Sentinel-2 + MODIS + Landsat 多源遥感 | 2018-2025</p>',
                    unsafe_allow_html=True)
    with col2:
        try:
            from cloud_utils.data_loader import load_all_monthly_stats
            monthly_mean, monthly_bloom = load_all_monthly_stats()
            if monthly_mean is not None:
                st.metric('最新 BHI (2025-12)', f'{monthly_mean[-1, -1]:.4f}')
                st.metric('2025 年均 BHI', f'{monthly_mean[-1].mean():.4f}')
                st.metric('历史最高水华面积%', f'{monthly_bloom.max():.1f}%')
        except Exception:
            pass

    st.markdown('---')
    st.markdown('### 📌 功能导航')
    cols = st.columns(4)
    with cols[0]:
        st.page_link('pages/01_Map.py', label='🗺️ 监测地图',
                     help='遥感指数数值分布图，年份/月份/指数切换，悬停查询',
                     use_container_width=True)
    with cols[1]:
        st.page_link('pages/02_Timeseries.py', label='📈 时序分析',
                     help='年际/季节变化趋势，水华面积统计',
                     use_container_width=True)
    with cols[2]:
        st.page_link('pages/03_Frequency_TVDI.py', label='🔥 频次+干旱',
                     help='水华频次 + TVDI 干旱指数，悬停查询',
                     use_container_width=True)
    with cols[3]:
        st.page_link('pages/04_Dashboard.py', label='⚠️ 预警仪表盘',
                     help='站点监测卡片，分级预警+报告导出',
                     use_container_width=True)

    st.markdown('---')
    st.info('👈 点击上方卡片进入各功能页面，或使用左侧边栏切换')


if __name__ == '__main__':
    main()
