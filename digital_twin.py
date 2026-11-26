import streamlit as st
import numpy as np
import plotly.graph_objects as go

# ---------------- 页面配置 ----------------
st.set_page_config(page_title="微创手术机器人电容传感数字孪生", layout="wide")
st.title("🩺 智能医学工程：微创手术机器人微位移电容传感数字孪生平台")
st.markdown("""
本平台基于**平行板电容器物理模型**，模拟微创手术机器人器械尖端的位移监测原理。
*拖动左侧参数，观察极板间距变化如何改变电容，进而实现微小位移的精准测量。*
""")

# ---------------- 常量定义 ----------------
EPSILON_0 = 8.854e-12  # 真空介电常数 F/m

# ---------------- 侧边栏：参数调节 ----------------
st.sidebar.header("⚙️ 核心参数调节 (可调)")

# 1. 材质选择
material = st.sidebar.selectbox(
    "极板间介质 (介电常数 ε_r)",
    ["真空 (1.0)", "空气 (1.0006)", "生物组织液 (约 80.0)", "特殊聚合物 (约 3.5)"],
    index=1
)
epsilon_r_dict = {"真空 (1.0)": 1.0, "空气 (1.0006)": 1.0006, "生物组织液 (约 80.0)": 80.0, "特殊聚合物 (约 3.5)": 3.5}
epsilon_r = epsilon_r_dict[material]

# 2. 极板面积 S
S = st.sidebar.slider("极板面积 S (m²)", min_value=0.001, max_value=0.050, value=0.010, step=0.001)

# 3. 固定电荷量 Q (模拟传感器充放电状态)
Q = st.sidebar.slider("极板带电量 Q (库仑)", min_value=1e-10, max_value=1e-8, value=5e-9, step=1e-10, format="%.1e")

# 4. 极板间距 d (模拟手术器械的微小移动)
st.sidebar.markdown("---")
st.sidebar.subheader("🔬 手术器械位移模拟")
d_mm = st.sidebar.slider("极板间距 d (毫米)", min_value=0.1, max_value=10.0, value=5.0, step=0.01)
d = d_mm * 1e-3  # 转换为米

# ---------------- 核心物理公式计算 ----------------
# 1. 电容 C = ε_0 * ε_r * S / d
C = (EPSILON_0 * epsilon_r * S) / d

# 2. 极板间电压 U = Q / C
U = Q / C

# 3. 电场强度 E = Q / (ε_0 * ε_r * S) (与d无关)
E = Q / (EPSILON_0 * epsilon_r * S)

# 4. 灵敏度计算 (基于微位移监测原理)
# 设定一个参考基准间距 d0 = 5.0 mm
d0 = 5.0e-3
C0 = (EPSILON_0 * epsilon_r * S) / d0
delta_C = C - C0
delta_d = d - d0
sensitivity = abs(delta_C / delta_d) if delta_d != 0 else 0

# ---------------- 主界面布局 ----------------
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("📊 实时物理量及医学工程监测")
    # 使用 Metric 展示核心数据
    st.metric(label="实时电容值 C (pF)", value=f"{C * 1e12:.3f} pF")
    st.metric(label="极板间电压 U (V)", value=f"{U:.3f} V")
    st.metric(label="电场强度 E (V/m)", value=f"{E:.2f} V/m")

    st.info(
        f"💡 **物理考点提示**：平行板电容器中，电场强度 \(E = Q / (\\varepsilon_0 \\varepsilon_r S)\)，与极板间距 \(d\) **无关**。因此当间距改变时，E 保持不变。")

    st.markdown("---")
    st.subheader("🤖 手术机器人力反馈与位移监测")
    st.write(f"当前器械尖端微小位移：**{(d - d0) * 1000:.3f} mm**")
    st.write(f"引起的电容变化量：**{(C - C0) * 1e12:.3f} pF**")

    # 模拟触觉反馈预警
    if abs(d - d0) > 2.0e-3:
        st.error("⚠️ **组织损伤预警**：器械位移过大，超过安全阈值 (2mm)！力反馈系统建议回退。")
    else:
        st.success("✅ **安全操作区**：位移处于精准操作范围内，组织损伤风险低。")

with col2:
    st.subheader("📈 数字孪生动态可视化")

    # 1. C-d 特性曲线
    d_array = np.linspace(0.1e-3, 10e-3, 200)
    C_array = (EPSILON_0 * epsilon_r * S) / d_array

    fig = go.Figure()
    # 画出理论曲线
    fig.add_trace(go.Scatter(x=d_array * 1000, y=C_array * 1e12, mode='lines', name='C-d 理论曲线',
                             line=dict(color='royalblue', width=3)))
    # 标记当前工作点
    fig.add_trace(go.Scatter(x=[d_mm], y=[C * 1e12], mode='markers', name='当前工作点',
                             marker=dict(color='red', size=12, symbol='star')))

    fig.update_layout(
        title="电容值随极板间距(d)变化特性曲线",
        xaxis_title="极板间距 d (mm)",
        yaxis_title="电容 C (pF)",
        hovermode="x unified",
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

    # 2. 简易的 2D 电容模型示意图
    fig2 = go.Figure()
    # 画上下极板 (用矩形表示)
    # 极板宽度随S变化(简单映射)
    plate_width = 2 * np.sqrt(S) * 50
    fig2.add_shape(type="rect", x0=-plate_width, y0=d_mm, x1=plate_width, y1=d_mm + 0.5, fillcolor="gray",
                   line=dict(color="black"))
    fig2.add_shape(type="rect", x0=-plate_width, y0=0, x1=plate_width, y1=0.5, fillcolor="gray",
                   line=dict(color="black"))

    # 画电场线
    for x in np.linspace(-plate_width + 0.5, plate_width - 0.5, 5):
        fig2.add_trace(
            go.Scatter(x=[x, x], y=[0.5, d_mm], mode='lines', line=dict(color='green', dash='dash'), showlegend=False))

    fig2.update_layout(
        title="平行板电容器物理模型孪生映射 (含电场线)",
        xaxis=dict(visible=False),
        yaxis=dict(title="距离 (mm)", range=[-1, 12]),
        height=300,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig2, use_container_width=True)
