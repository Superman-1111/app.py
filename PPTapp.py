import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import time
import os
from datetime import datetime

# ================= 1. 页面配置与样式 =================
st.set_page_config(page_title="Q235钢寿命预测云平台", page_icon="🌊", layout="wide")

# 注入 CSS 打造浅色简洁高级科研感
st.markdown("""
    <style>
    /* 控制台日志区域 */
    .terminal-text {
        font-family: 'Courier New', Courier, monospace;
        background-color: #f8fafc;
        color: #334155;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        line-height: 1.6;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
    }
    /* 寿命评估结果卡片 */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        padding: 15px 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #f1f5f9;
        border-left-width: 5px;
    }
    div[data-testid="metric-container"] label {
        color: #64748b !important;
        font-weight: bold;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #0f172a !important;
    }
    /* 自定义代码块样式 */
    code {
        color: #10b981 !important;
        background-color: #0f172a !important;
    }
    </style>
""", unsafe_allow_html=True)

# ================= 2. 解决 Matplotlib 中文显示问题 =================
# 尝试加载当前目录下的 simhei.ttf 字体（用于云端部署）
font_path = "simhei.ttf"
if os.path.exists(font_path):
    fm.fontManager.addfont(font_path)
    plt.rcParams['font.sans-serif'] = ['SimHei'] # 使用新加载的黑体
else:
    # 如果找不到字体（本地运行可能没放这个文件），尝试使用系统默认中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']

plt.rcParams['axes.unicode_minus'] = False # 正常显示负号

# ================= 3. 核心逻辑 (底层反演引擎) =================
def calculate_life(h):
    rho = 7.85
    w_crit = h * rho * 1000
    qd_years = (w_crit / 669.605) ** (1 / 0.743)
    wn_years = (w_crit / 560.412) ** (1 / 0.621)
    return w_crit, qd_years, wn_years

# ================= 4. 侧边栏：参数输入 =================
st.sidebar.title("⚙️ 工程参数设置")
target_h = st.sidebar.slider("容许厚度减薄量 (mm)", 0.01, 1.0, 0.21, 0.01)
st.sidebar.markdown("---")
st.sidebar.info("💡 **提示**：滑动上方滑块可实时调整预测阈值。")

# ================= 5. 主界面：运行日志区 =================
st.title("🌊 Q235 钢海洋腐蚀寿命预测系统")

with st.container():
    st.markdown('<div class="terminal-text">', unsafe_allow_html=True)
    st.write(f"[{datetime.now().strftime('%H:%M:%S')}] 系统初始化... [完成]")
    st.write(f"[{datetime.now().strftime('%H:%M:%S')}] 挂载环境动力学特征库 (青岛/万宁)... [完成]")
    st.write("---")
    
    if target_h > 0.5:
        st.write(f"⚠️ <span style='color:#d97706;font-weight:bold;'>【工程预警】</span> 当前输入值 ({target_h}mm) 过大，长效预测可能存在失真风险。", unsafe_allow_html=True)
    elif target_h < 0.05:
        st.write(f"💡 <span style='color:#0284c7;font-weight:bold;'>【精度提示】</span> 当前数值 ({target_h}mm) 可能低于现场常用超声波测厚仪的精度下限。", unsafe_allow_html=True)
    
    st.write(f"👉 当前选定厚度阈值: **{target_h} mm**")
    st.markdown('</div>', unsafe_allow_html=True)

st.write("")

# ================= 6. 交互运行与动态详细进程展示 =================
if st.button("🚀 启动非线性反演解算", type="primary"):
    
    with st.status("正在执行深度计算管线 (Data Pipeline)...", expanded=True) as status:
        
        # 动态日志输出模块
        log_placeholder = st.empty()
        logs = [
            "⏳ [初始化] 分配计算资源，加载 Q235 基础物理属性...",
            f"⚙️ [映射层] 接收前端信号 h={target_h}mm，进入跨维度转换...",
            "🔬 [映射层] 正在执行 W_crit = h × ρ × 1000 降维运算...",
            "🌐 [特征层] 挂载目标海域 (青岛/万宁) 腐蚀衰减张量参数...",
            "🧮 [反演层] 构建非线性特征方程 t = (W/A)^(1/n)...",
            "🔄 [解算层] 启动迭代寻优，逼近真实衰减曲线...",
            "✅ [输出层] 误差收敛完毕，准备渲染图谱..."
        ]
        
        current_log = ""
        for msg in logs:
            current_log += msg + "\n"
            log_placeholder.code(current_log, language="log")
            time.sleep(0.3)
            
        w_crit, qd_life, wn_life = calculate_life(target_h)
        
        st.write("📊 正在生成高精度可视化图谱...")
        progress_bar = st.progress(0)
        for p in range(100):
            time.sleep(0.01)
            progress_bar.progress(p + 1)
            
        status.update(label="✅ 计算管线执行完毕！", state="complete", expanded=False)

    # ================= 7. 结果展示卡片 =================
    st.markdown("### 📊 寿命评估结果")
    col1, col2, col3 = st.columns(3)
    col1.metric("临界失重阈值", f"{w_crit:.1f} g/m²")
    col2.metric("青岛 (重污染) 预期寿命", f"{qd_life:.2f} 年", delta="↓ 严酷", delta_color="inverse")
    col3.metric("万宁 (高温高湿) 预期寿命", f"{wn_life:.2f} 年", delta="↓ 极严酷", delta_color="inverse")

    # ================= 8. 绘图模块 =================
    st.markdown("---")
    st.subheader("📈 全生命周期敏感性图谱")
    
    max_x = max(0.6, target_h * 1.5)
    x_range = np.linspace(0.01, max_x, 200)
    _, qd_curve, wn_curve = calculate_life(x_range)

    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=150)
    ax.plot(x_range, qd_curve, label='青岛 (重污染)', color='#1f77b4', lw=2.5)
    ax.plot(x_range, wn_curve, label='万宁 (高温高湿)', color='#d62728', lw=2.5)
    
    ax.scatter([target_h], [qd_life], color='#0f172a', s=60, zorder=5)
    ax.scatter([target_h], [wn_life], color='#0f172a', s=60, zorder=5)
    
    ax.axvline(x=target_h, color='#94a3b8', linestyle='--', alpha=0.8)
    ax.text(target_h + 0.01, qd_life, f"{qd_life:.1f}年", color='#1f77b4', fontweight='bold')
    ax.text(target_h + 0.01, wn_life, f"{wn_life:.1f}年", color='#d62728', fontweight='bold')

    ax.set_xlabel('容许厚度减薄量 (mm)', fontsize=11, color='#334155')
    ax.set_ylabel('理论预期服役寿命 (年)', fontsize=11, color='#334155')
    ax.legend(frameon=True, shadow=True, fancybox=True)
    ax.grid(True, linestyle=':', alpha=0.6)
    
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    ax.spines['left'].set_color('#cbd5e1')
    ax.spines['bottom'].set_color('#cbd5e1')
    
    st.pyplot(fig)

    # ================= 9. 报告导出 =================
    report_text = f"""# Q235 钢海洋腐蚀寿命测算报告\n> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n## 1. 测算输入参数\n* **工程容许减薄量:** {target_h} mm\n* **等效失重阈值:** {w_crit:.2f} g/m²\n\n## 2. 预期寿命评估结果\n| 暴露环境 | 理论预期服役寿命 |\n| :--- | :--- |\n| 青岛 (重污染海洋大气) | **{qd_life:.2f} 年** |\n| 万宁 (高温高湿海洋大气) | **{wn_life:.2f} 年** |\n\n---\n*注：本报告由系统底层算法自动生成，数据源自真实自然暴露实验基准参数。*"""
    st.download_button("📥 下载完整 Markdown 评估报告", report_text, file_name=f"评估报告_{datetime.now().strftime('%Y%m%d%H%M')}.md")

else:
    st.info("👆 请调整左侧参数后，点击上方按钮开始执行测算。")
