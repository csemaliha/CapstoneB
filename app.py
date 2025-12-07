# app.py (Updated: Removed unwanted texts & summary stats)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import pickle

# ============================ PAGE CONFIG ============================
st.set_page_config(
    page_title="Diabetes Risk Predictor Dashboard",
    page_icon="doctor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================ PREMIUM CSS ============================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #2d1b69 100%);
        font-family: 'Inter', sans-serif;
        color: #e0f2fe;
    }
    
    .block-container {
        padding: 2rem;
    }
    
    h1, h2, h3, h4 {
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    
    .glass-card {
        background: rgba(15, 23, 42, 0.7);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.8rem 0;
        border: 1px solid rgba(148, 163, 184, 0.25);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        transition: all 0.4s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5), 0 0 30px rgba(167, 139, 250, 0.3);
        border: 1px solid rgba(167, 139, 250, 0.5);
    }
    
    .stat-card {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(99, 102, 241, 0.15));
        backdrop-filter: blur(12px);
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        border: 1px solid rgba(99, 102, 241, 0.3);
        transition: all 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 30px rgba(99, 102, 241, 0.3);
    }

    .risk-high { background: linear-gradient(135deg, #fee2e2, #fecaca); color: #991b1b; }
    .risk-med { background: linear-gradient(135deg, #fef3c7, #fde68a); color: #92400e; }
    .risk-low { background: linear-gradient(135deg, #dcfce7, #bbf7d0); color: #166534; }
</style>
""", unsafe_allow_html=True)

# ============================ HEADER ============================
col1, col2 = st.columns([1, 6])
with col1:
    st.image("https://img.icons8.com/fluency/120/diabetes.png", width=110)
with col2:
    st.markdown("""
        <h1 style='margin:0; background: linear-gradient(90deg, #60a5fa, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            Diabetes Risk Predictor Dashboard
        </h1>
    """, unsafe_allow_html=True)

st.markdown("---")

# ============================ DATA LOADING (Precomputed Only) ============================
pkl_path = 'result.pkl'

if os.path.exists(pkl_path):
    with open(pkl_path, 'rb') as f:
        result = pickle.load(f)
    data = result['data']
    categorical_columns = result['categorical_columns']
    numerical_columns = result['numerical_columns']
    st.success("Precomputed dataset loaded from result.pkl")
else:
    st.error(f"Precomputed file {pkl_path} not found. Please run precompute.py first.")
    st.stop()

# ============================ SIDEBAR ============================
with st.sidebar:
    st.markdown("<h2 style='text-align:center; background: linear-gradient(90deg, #60a5fa, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>Navigation</h2>", unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class='glass-card' style='padding:1.5rem; text-align:center; margin:1rem 0;'>
        <h3 style='color:#60a5fa; margin:0;'>Dataset Stats</h3>
        <p style='color:#e0f2fe; font-size:1.6rem; margin:0.5rem 0;'><b>{len(data):,}</b> Records</p>
        <p style='color:#94a3b8;'>Missing: <b style='color:#fca5a5;'>{data.isnull().sum().sum()}</b></p>
        <p style='color:#94a3b8;'>Duplicates: <b style='color:#fcd34d;'>{data.duplicated().sum()}</b></p>
    </div>
    """, unsafe_allow_html=True)

    analysis_type = st.radio(
        "Select View",
        ["Overview", "Categorical", "Numerical", "Correlation", "Pair Plot", 
         "Risk Factor Guide", "Patient Risk Score"],
        index=0
    )

# ============================ RISK FACTOR GUIDE ============================
if analysis_type == "Risk Factor Guide":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Recommended Healthy Ranges for Diabetes Risk Factors")
    
    guide_data = {
        "Feature": ["Age", "BMI", "Blood Glucose Level", "HbA1c", "Blood Pressure (Systolic)", "Blood Pressure (Diastolic)", "Insulin", "Skin Thickness"],
        "Normal Range": ["18–65 (lower risk)", "18.5–24.9", "<100 mg/dL (fasting)", "<5.7%", "90–120 mmHg", "60–80 mmHg", "16–166 μU/mL", "Not a strong predictor"],
        "High Risk": [">65 or <18", "≥30 (Obese)", "≥126 mg/dL", "≥6.5%", "≥140 mmHg", "≥90 mmHg", ">200 μU/mL", "—"],
        "Source": ["General", "WHO", "ADA", "ADA", "AHA", "AHA", "Medical Standard", "Limited evidence"]
    }
    guide_df = pd.DataFrame(guide_data)
    st.table(guide_df.style.set_properties(**{'text-align': 'left'}))
    st.markdown("</div>", unsafe_allow_html=True)

# ============================ PATIENT RISK SCORE ============================
elif analysis_type == "Patient Risk Score":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Check Diabetes Risk for a Patient")
    
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("Age", 0, 120, 45)
        bmi = st.number_input("BMI", 10.0, 60.0, 25.0, step=0.1)
        glucose = st.number_input("Blood Glucose (mg/dL)", 50, 300, 100)
        bp_sys = st.number_input("Blood Pressure Systolic", 70, 250, 120)
    with col2:
        insulin = st.number_input("Insulin (μU/mL)", 0, 900, 80)
        hba1c = st.number_input("HbA1c (%)", 3.0, 18.0, 5.5, step=0.1)
        bp_dia = st.number_input("Blood Pressure Diastolic", 40, 150, 80)
        skin = st.number_input("Skin Thickness (mm)", 0, 100, 20)
    
    if st.button("Calculate Risk"):
        score = 0
        reasons = []
        
        if bmi >= 30: score += 3; reasons.append("Obesity (BMI ≥30)")
        elif bmi >= 25: score += 1; reasons.append("Overweight")
        
        if glucose >= 126: score += 4; reasons.append("High Fasting Glucose")
        elif glucose >= 100: score += 2; reasons.append("Prediabetes Glucose")
        
        if hba1c >= 6.5: score += 5; reasons.append("Diabetes-level HbA1c")
        elif hba1c >= 5.7: score += 2; reasons.append("Prediabetes HbA1c")
        
        if bp_sys >= 140 or bp_dia >= 90: score += 2; reasons.append("Hypertension")
        if age > 65: score += 1; reasons.append("Age >65")
        if insulin > 200: score += 1; reasons.append("High Insulin")
        
        if score >= 8:
            risk = "HIGH RISK"
            color = "risk-high"
            advice = "Immediate medical consultation recommended."
        elif score >= 4:
            risk = "MODERATE RISK"
            color = "risk-med"
            advice = "Lifestyle changes & regular checkups advised."
        else:
            risk = "LOW RISK"
            color = "risk-low"
            advice = "Keep up the healthy lifestyle!"
        
        st.markdown(f"""
        <div class='glass-card {color}' style='padding:2rem; text-align:center;'>
            <h2>{risk}</h2>
            <h4>Risk Score: <b>{score}</b></h4>
            <p><b>Reasons:</b> {', '.join(reasons) if reasons else 'All parameters in safe range'}</p>
            <p style='font-size:1.1rem; margin-top:1rem;'><b>Recommendation:</b> {advice}</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ============================ ORIGINAL VIEWS (Modified: No Summary Stats) ============================
elif analysis_type == "Overview":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Dataset Overview")

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown("<div class='stat-card'><h3>Total Patients</h3><h2 style='color:#60a5fa'>{:,}</h2></div>".format(len(data)), unsafe_allow_html=True)
    with c2: st.markdown("<div class='stat-card'><h3>Features</h3><h2 style='color:#a78bfa'>{}</h2></div>".format(len(data.columns)), unsafe_allow_html=True)
    with c3: st.markdown("<div class='stat-card'><h3>Missing</h3><h2 style='color:#fca5a5'>{}</h2></div>".format(data.isnull().sum().sum()), unsafe_allow_html=True)
    with c4: st.markdown("<div class='stat-card'><h3>Duplicates</h3><h2 style='color:#fcd34d'>{}</h2></div>".format(data.duplicated().sum()), unsafe_allow_html=True)

    st.markdown("### Column Information")
    info_df = pd.DataFrame({'Column': data.columns, 'Type': data.dtypes.astype(str), 'Non-Null': data.count().values, 'Missing %': (data.isnull().mean()*100).round(2)})
    fig = go.Figure(data=[go.Table(
        header=dict(values=list(info_df.columns), fill_color='#1e293b', font=dict(color='#e0f2fe')),
        cells=dict(values=[info_df[k] for k in info_df.columns], fill_color='#0f172a', font=dict(color='#94a3b8'))
    )])
    fig.update_layout(margin=dict(t=0,b=0,l=0,r=0))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif analysis_type == "Categorical":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Categorical Features – Vibrant Analysis")

    selected_col = st.selectbox("Choose a categorical feature", categorical_columns)

    value_counts = data[selected_col].value_counts().head(15)
    labels = value_counts.index.astype(str)
    counts = value_counts.values

    vibrant_colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FECA57", "#DDA0DD", "#98D8C8", "#F7DC6F", 
                      "#BB8FCE", "#85C1E2", "#FFB8B8", "#C7ECEE", "#74B9FF", "#A29BFE", "#FD79A8"]

    fig = go.Figure(data=[go.Bar(
        y=labels,
        x=counts,
        orientation='h',
        marker=dict(color=vibrant_colors[:len(labels)], line=dict(width=2, color='rgba(255,255,255,0.3)')),
        text=counts,
        textposition='outside',
        texttemplate='<b>%{text:,}</b>',
        hovertemplate='<b>%{y}</b>: %{x:,} patients<extra></extra>'
    )])

    fig.update_layout(
        title=f"Distribution of <span style='color:#c084fc'>{selected_col.replace('_', ' ').title()}</span>",
        title_x=0.5,
        xaxis_title="Count",
        yaxis=dict(autorange="reversed"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=max(550, len(labels)*40),
        font=dict(color="#e0f2fe")
    )

    st.plotly_chart(fig, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"<div class='stat-card' style='border-left:5px solid #FF6B6B; background:linear-gradient(135deg,#FF6B6B22,#FF8E8E22);'><p style='color:#FF6B6B'>Unique Values</p><h3>{data[selected_col].nunique():,}</h3></div>", unsafe_allow_html=True)
    with col2:
        top_val = value_counts.index[0]
        top_count = value_counts.iloc[0]
        st.markdown(f"<div class='stat-card' style='border-left:5px solid #4ECDC4; background:linear-gradient(135deg,#4ECDC422,#66E0D822);'><p style='color:#4ECDC4'>Most Common</p><h4>{top_val}</h4><p style='margin:0; color:#ccc'>{top_count:,} patients</p></div>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div class='stat-card' style='border-left:5px solid #96CEB4; background:linear-gradient(135deg,#96CEB422,#B8E6B822);'><p style='color:#96CEB4'>Dominance</p><h3>{(top_count/len(data)*100):.1f}%</h3></div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

elif analysis_type == "Numerical":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Numerical Feature Analysis")
    num_col = st.selectbox("Select feature", numerical_columns)

    fig = make_subplots(rows=1, cols=2, subplot_titles=("Distribution", "Box Plot"))
    fig.add_trace(go.Histogram(x=data[num_col].dropna(), marker_color="#60a5fa", nbinsx=40), row=1, col=1)
    fig.add_trace(go.Box(y=data[num_col], marker_color="#c084fc"), row=1, col=2)
    fig.update_layout(height=500, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color="#e0f2fe"))
    st.plotly_chart(fig, use_container_width=True)

    # Summary Statistics removed as requested
    st.info("Summary statistics table has been removed from this view.")

    st.markdown("</div>", unsafe_allow_html=True)

elif analysis_type == "Correlation":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Interactive Correlation Heatmap")
    corr = data[numerical_columns].corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr.values, x=corr.columns, y=corr.columns,
        colorscale="RdBu", zmid=0, text=corr.values,
        texttemplate="%{text:.2f}", textfont={"size":12}
    ))
    fig.update_layout(height=700, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color="#e0f2fe"))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif analysis_type == "Pair Plot":
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("Pairwise Relationships")
    cols = st.multiselect("Select columns (max 6)", numerical_columns, default=numerical_columns[:min(5, len(numerical_columns))])
    if len(cols) >= 2:
        fig = px.scatter_matrix(data[cols], height=800, color_discrete_sequence=px.colors.qualitative.Vivid)
        fig.update_traces(diagonal_visible=False, marker=dict(size=6, opacity=0.7))
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least 2 columns")
    st.markdown("</div>", unsafe_allow_html=True)

# ============================ FOOTER (Cleaned) ============================
st.markdown("""
<div style='text-align:center; padding:3rem; color:#64748b; margin-top:4rem;'>
    <p>Diabetes Risk Predictor Dashboard</p>
</div>
""", unsafe_allow_html=True)