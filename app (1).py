import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Pilotage Projet IA – Prédiction Churn Télécom",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Mono:wght@400;700&display=swap');
    
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Space Mono', monospace !important; }
    
    .stMetric { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                 padding: 1rem; border-radius: 12px; border-left: 4px solid #e94560; }
    .stMetric label { color: #a8a8b3 !important; font-size: 0.8rem !important; }
    .stMetric [data-testid="stMetricValue"] { color: #fff !important; font-family: 'Space Mono', monospace !important; }
    .stMetric [data-testid="stMetricDelta"] { font-size: 0.8rem !important; }

    div[data-testid="stSidebar"] { background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%); }
    div[data-testid="stSidebar"] * { color: #c8c8d8 !important; }
    
    .signal-rouge { background: #ff4d4d22; border-left: 4px solid #ff4d4d; padding: 0.8rem 1rem; border-radius: 8px; margin-bottom: 0.5rem; }
    .signal-orange { background: #ff994d22; border-left: 4px solid #ff994d; padding: 0.8rem 1rem; border-radius: 8px; margin-bottom: 0.5rem; }
    .signal-vert { background: #4dff8822; border-left: 4px solid #4dff88; padding: 0.8rem 1rem; border-radius: 8px; margin-bottom: 0.5rem; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# DATA — Scénario : Prédiction du churn client pour un opérateur télécom
# Durée : 6 mois | Budget : 180 000 € | Équipe : 7 personnes
# ──────────────────────────────────────────────

EQUIPE = {
    "Anis Menaa": {"role": "Chef de Projet IA", "type": "Management", "tj": 650, "competences": {"Gestion de projet": 9, "ML/IA": 7, "Communication": 9, "Budget": 8, "Leadership": 9}},
    "Clara Dupont": {"role": "Data Engineer", "type": "Technique", "tj": 550, "competences": {"Python": 9, "SQL": 9, "Spark": 8, "Cloud": 7, "Docker": 7}},
    "Julien Morel": {"role": "Data Scientist Senior", "type": "Technique", "tj": 600, "competences": {"ML/IA": 9, "Python": 9, "Stats": 9, "NLP": 6, "MLOps": 7}},
    "Sofia Benmoussa": {"role": "Data Scientist Junior", "type": "Technique", "tj": 400, "competences": {"ML/IA": 6, "Python": 7, "Stats": 6, "Visualisation": 8, "NLP": 5}},
    "Marc Lefèvre": {"role": "Data Analyst", "type": "Métier", "tj": 450, "competences": {"SQL": 8, "Excel": 9, "Visualisation": 9, "Métier Télécom": 8, "Stats": 6}},
    "Nadia Kessler": {"role": "Product Owner", "type": "Métier", "tj": 500, "competences": {"Métier Télécom": 9, "Communication": 8, "UX": 7, "Agile": 9, "Tests": 7}},
    "Thomas Ricci": {"role": "MLOps Engineer", "type": "Technique", "tj": 580, "competences": {"Docker": 9, "CI/CD": 9, "Cloud": 9, "Python": 7, "Monitoring": 8}},
}

# Phases du projet
PHASES = [
    {"nom": "Cadrage & Données", "debut": "2026-01-05", "fin_prev": "2026-02-06", "fin_reelle": "2026-02-13", "budget_prev": 25000, "budget_reel": 27500, "qualite": 85},
    {"nom": "Exploration & Feature Eng.", "debut": "2026-02-10", "fin_prev": "2026-03-13", "fin_reelle": "2026-03-20", "budget_prev": 30000, "budget_reel": 33000, "qualite": 80},
    {"nom": "Modélisation", "debut": "2026-03-16", "fin_prev": "2026-04-24", "fin_reelle": None, "budget_prev": 45000, "budget_reel": 38000, "qualite": 88},
    {"nom": "Évaluation & Optimisation", "debut": "2026-04-20", "fin_prev": "2026-05-15", "fin_reelle": None, "budget_prev": 35000, "budget_reel": 0, "qualite": None},
    {"nom": "Déploiement & MLOps", "debut": "2026-05-11", "fin_prev": "2026-06-12", "fin_reelle": None, "budget_prev": 30000, "budget_reel": 0, "qualite": None},
    {"nom": "Recette & Transfert", "debut": "2026-06-08", "fin_prev": "2026-06-30", "fin_reelle": None, "budget_prev": 15000, "budget_reel": 0, "qualite": None},
]

# Livrables
LIVRABLES = [
    {"nom": "Cahier des charges fonctionnel", "phase": 0, "statut": "✅ Livré", "date_livraison": "2026-01-23", "qualite": 90},
    {"nom": "Pipeline d'ingestion données", "phase": 0, "statut": "✅ Livré", "date_livraison": "2026-02-10", "qualite": 82},
    {"nom": "Rapport d'exploration (EDA)", "phase": 1, "statut": "✅ Livré", "date_livraison": "2026-03-06", "qualite": 88},
    {"nom": "Dataset enrichi (features)", "phase": 1, "statut": "✅ Livré", "date_livraison": "2026-03-18", "qualite": 78},
    {"nom": "Modèle baseline (Logistic Reg.)", "phase": 2, "statut": "✅ Livré", "date_livraison": "2026-04-01", "qualite": 85},
    {"nom": "Modèle XGBoost optimisé", "phase": 2, "statut": "🔄 En cours", "date_livraison": None, "qualite": None},
    {"nom": "Rapport de benchmark modèles", "phase": 3, "statut": "📋 Planifié", "date_livraison": None, "qualite": None},
    {"nom": "API de scoring (FastAPI)", "phase": 4, "statut": "📋 Planifié", "date_livraison": None, "qualite": None},
    {"nom": "Dashboard métier Streamlit", "phase": 4, "statut": "📋 Planifié", "date_livraison": None, "qualite": None},
    {"nom": "Documentation & formation", "phase": 5, "statut": "📋 Planifié", "date_livraison": None, "qualite": None},
]

# KPIs individuels (jours travaillés, tâches terminées, satisfaction, formation)
np.random.seed(42)
KPI_INDIVIDUEL = {}
for nom, info in EQUIPE.items():
    KPI_INDIVIDUEL[nom] = {
        "jours_planifies": np.random.randint(50, 80),
        "jours_realises": np.random.randint(35, 65),
        "taches_terminees": np.random.randint(8, 25),
        "taches_totales": np.random.randint(20, 35),
        "satisfaction": round(np.random.uniform(3.2, 4.8), 1),
        "heures_formation": np.random.randint(4, 24),
    }

# Courbe budgétaire semaine par semaine (Earned Value)
semaines = pd.date_range("2026-01-05", periods=26, freq="W-MON")
budget_prevu_cumul = np.array([7000, 14000, 20000, 25000, 30000, 36000, 43000, 50000, 58000, 66000, 75000, 84000, 93000, 103000, 113000, 123000, 133000, 143000, 150000, 158000, 165000, 170000, 174000, 177000, 179000, 180000])
budget_reel_cumul = np.array([7500, 15200, 21800, 27500, 33500, 40000, 47500, 55000, 63000, 71000, 79500, 88000, 95000, 98500, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
valeur_acquise = np.array([6500, 13000, 19000, 24000, 28500, 34000, 41000, 48000, 55000, 62000, 70000, 78000, 86000, 92000, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])

# Aujourd'hui = semaine 14
idx_now = 13
budget_reel_cumul = budget_reel_cumul[:idx_now+1]
valeur_acquise = valeur_acquise[:idx_now+1]

# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎯 Projet IA Télécom")
    st.markdown("**Prédiction du Churn Client**")
    st.markdown("*Opérateur : TélécomPlus*")
    st.divider()
    st.markdown(f"📅 **Date du jour** : {datetime.now().strftime('%d/%m/%Y')}")
    st.markdown(f"⏱️ **Semaine projet** : S14 / S26")
    st.markdown(f"💰 **Budget total** : 180 000 €")
    st.markdown(f"👥 **Équipe** : {len(EQUIPE)} membres")
    st.divider()
    
    page = st.radio("Navigation", [
        "🏠 Vue d'ensemble",
        "💰 Suivi Budgétaire",
        "📅 Délais & Planning",
        "✅ Livrables & Qualité",
        "👤 KPIs Individuels",
        "🧠 Compétences & Formation",
        "⚠️ Signaux Faibles",
    ])

# ──────────────────────────────────────────────
# PAGES
# ──────────────────────────────────────────────

if page == "🏠 Vue d'ensemble":
    st.markdown("# 📊 Tableau de Bord – Projet Prédiction Churn")
    st.markdown("**Objectif** : Développer un modèle de Machine Learning prédisant le départ des clients de TélécomPlus, réduire le churn de 15% en 6 mois.")
    
    # Métriques clés
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Avancement global", "54%", "+4% vs prev.")
    with c2:
        st.metric("Budget consommé", f"{budget_reel_cumul[-1]/1000:.0f}k / 180k €", f"{(budget_reel_cumul[-1]-budget_prevu_cumul[idx_now])/1000:+.1f}k €")
    with c3:
        st.metric("Retard cumulé", "+12 jours", "+5j", delta_color="inverse")
    with c4:
        st.metric("Qualité moy. livrables", "85%", "+2%")
    
    st.divider()
    
    # Earned Value chart
    col1, col2 = st.columns([2, 1])
    with col1:
        fig_ev = go.Figure()
        fig_ev.add_trace(go.Scatter(x=semaines, y=budget_prevu_cumul, name="Budget Prévu (PV)", line=dict(color="#636EFA", dash="dash", width=2)))
        fig_ev.add_trace(go.Scatter(x=semaines[:idx_now+1], y=budget_reel_cumul, name="Coût Réel (AC)", line=dict(color="#EF553B", width=3)))
        fig_ev.add_trace(go.Scatter(x=semaines[:idx_now+1], y=valeur_acquise, name="Valeur Acquise (EV)", line=dict(color="#00CC96", width=3)))
        fig_ev.add_vline(x=str(semaines[idx_now].date()), line_dash="dot", line_color="yellow")
        fig_ev.update_layout(title="📈 Earned Value Management (EVM)", template="plotly_dark",
                             height=400, legend=dict(orientation="h", y=-0.15),
                             paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
        st.plotly_chart(fig_ev, use_container_width=True)
    
    with col2:
        # Avancement par phase
        phases_df = pd.DataFrame(PHASES)
        avancement = [100, 100, 60, 0, 0, 0]
        fig_phase = go.Figure(go.Bar(
            y=[p["nom"] for p in PHASES],
            x=avancement,
            orientation='h',
            marker_color=["#00CC96" if a == 100 else "#636EFA" if a > 0 else "#3a3a5c" for a in avancement],
            text=[f"{a}%" for a in avancement],
            textposition="inside",
        ))
        fig_phase.update_layout(title="Avancement par phase", template="plotly_dark", height=400,
                                xaxis=dict(range=[0, 105]), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
        st.plotly_chart(fig_phase, use_container_width=True)
    
    # Équipe
    st.markdown("### 👥 Équipe Projet")
    team_df = pd.DataFrame([{"Nom": k, "Rôle": v["role"], "Type": v["type"], "TJ (€)": v["tj"]} for k, v in EQUIPE.items()])
    st.dataframe(team_df, use_container_width=True, hide_index=True)


elif page == "💰 Suivi Budgétaire":
    st.markdown("# 💰 Suivi Budgétaire")
    
    # Indicateurs EVM
    pv = budget_prevu_cumul[idx_now]
    ac = budget_reel_cumul[-1]
    ev = valeur_acquise[-1]
    cpi = ev / ac if ac else 0
    spi = ev / pv if pv else 0
    eac = 180000 / cpi if cpi else 0
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("CPI (Perf. Coût)", f"{cpi:.2f}", "< 1 = dépassement" if cpi < 1 else "> 1 = économie", delta_color="inverse" if cpi < 1 else "normal")
    with c2:
        st.metric("SPI (Perf. Délai)", f"{spi:.2f}", "< 1 = retard" if spi < 1 else "OK")
    with c3:
        st.metric("EAC (Estimation finale)", f"{eac/1000:.0f}k €", f"{(eac-180000)/1000:+.1f}k €", delta_color="inverse")
    with c4:
        st.metric("Écart budgétaire", f"{(ev-ac)/1000:+.1f}k €", "Surcoût" if ev < ac else "Économie", delta_color="inverse" if ev < ac else "normal")

    st.divider()
    
    # Budget par phase
    fig_budget = go.Figure()
    noms = [p["nom"] for p in PHASES]
    prevus = [p["budget_prev"] for p in PHASES]
    reels = [p["budget_reel"] for p in PHASES]
    fig_budget.add_trace(go.Bar(name="Prévu", x=noms, y=prevus, marker_color="#636EFA"))
    fig_budget.add_trace(go.Bar(name="Réel", x=noms, y=reels, marker_color="#EF553B"))
    fig_budget.update_layout(barmode="group", title="Budget prévu vs réel par phase", template="plotly_dark",
                             height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
    st.plotly_chart(fig_budget, use_container_width=True)
    
    # Répartition des coûts par type
    col1, col2 = st.columns(2)
    with col1:
        labels_cout = ["Ressources humaines", "Infrastructure cloud", "Licences logicielles", "Formation", "Marge"]
        values_cout = [72000, 12000, 5500, 4000, 5000]
        fig_pie = px.pie(values=values_cout, names=labels_cout, title="Répartition des coûts engagés",
                         color_discrete_sequence=px.colors.sequential.Tealgrn, hole=0.45)
        fig_pie.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_pie, use_container_width=True)
    with col2:
        # Coût par collaborateur
        cout_collab = {nom: KPI_INDIVIDUEL[nom]["jours_realises"] * EQUIPE[nom]["tj"] for nom in EQUIPE}
        fig_cc = px.bar(x=list(cout_collab.keys()), y=list(cout_collab.values()), title="Coût par collaborateur (€)",
                        color=list(cout_collab.values()), color_continuous_scale="Burg")
        fig_cc.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)",
                             xaxis_tickangle=-30, showlegend=False)
        st.plotly_chart(fig_cc, use_container_width=True)


elif page == "📅 Délais & Planning":
    st.markdown("# 📅 Délais & Gantt Projet")
    
    # Gantt
    gantt_data = []
    colors = {"Terminé": "#00CC96", "En cours": "#636EFA", "Planifié": "#3a3a5c"}
    for p in PHASES:
        statut = "Terminé" if p["fin_reelle"] else ("En cours" if p["budget_reel"] > 0 else "Planifié")
        fin = p["fin_reelle"] if p["fin_reelle"] else p["fin_prev"]
        gantt_data.append(dict(Task=p["nom"], Start=p["debut"], Finish=fin, Statut=statut))
    gantt_df = pd.DataFrame(gantt_data)
    fig_gantt = px.timeline(gantt_df, x_start="Start", x_end="Finish", y="Task", color="Statut",
                            color_discrete_map=colors, title="Diagramme de Gantt")
    fig_gantt.add_vline(x=str(datetime.now().date()), line_dash="dot", line_color="yellow")
    fig_gantt.update_layout(template="plotly_dark", height=400, paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(26,26,46,0.8)", yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_gantt, use_container_width=True)
    
    # Retards
    st.markdown("### ⏱️ Analyse des retards")
    retard_data = []
    for p in PHASES:
        if p["fin_reelle"]:
            r = (pd.to_datetime(p["fin_reelle"]) - pd.to_datetime(p["fin_prev"])).days
            retard_data.append({"Phase": p["nom"], "Retard (jours)": r})
    if retard_data:
        fig_retard = px.bar(pd.DataFrame(retard_data), x="Phase", y="Retard (jours)", 
                            color="Retard (jours)", color_continuous_scale="OrRd",
                            title="Retard par phase terminée")
        fig_retard.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
        st.plotly_chart(fig_retard, use_container_width=True)


elif page == "✅ Livrables & Qualité":
    st.markdown("# ✅ Suivi des Livrables & Qualité")
    
    c1, c2, c3 = st.columns(3)
    livres = sum(1 for l in LIVRABLES if "Livré" in l["statut"])
    en_cours = sum(1 for l in LIVRABLES if "En cours" in l["statut"])
    planifies = sum(1 for l in LIVRABLES if "Planifié" in l["statut"])
    with c1:
        st.metric("Livrés", f"{livres}/{len(LIVRABLES)}")
    with c2:
        st.metric("En cours", en_cours)
    with c3:
        qualites = [l["qualite"] for l in LIVRABLES if l["qualite"]]
        st.metric("Score qualité moyen", f"{np.mean(qualites):.0f}/100")
    
    # Table livrables
    liv_df = pd.DataFrame(LIVRABLES)[["nom", "statut", "date_livraison", "qualite"]]
    liv_df.columns = ["Livrable", "Statut", "Date livraison", "Score qualité"]
    st.dataframe(liv_df, use_container_width=True, hide_index=True)
    
    # Qualité par livrable
    livres_q = [l for l in LIVRABLES if l["qualite"]]
    fig_q = go.Figure(go.Bar(
        x=[l["nom"][:25] for l in livres_q],
        y=[l["qualite"] for l in livres_q],
        marker_color=["#00CC96" if l["qualite"] >= 85 else "#FFA15A" if l["qualite"] >= 75 else "#EF553B" for l in livres_q],
        text=[f'{l["qualite"]}%' for l in livres_q],
        textposition="outside"
    ))
    fig_q.add_hline(y=80, line_dash="dash", line_color="yellow", annotation_text="Seuil qualité (80%)")
    fig_q.update_layout(title="Score qualité par livrable", template="plotly_dark", height=400,
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)", xaxis_tickangle=-25)
    st.plotly_chart(fig_q, use_container_width=True)


elif page == "👤 KPIs Individuels":
    st.markdown("# 👤 KPIs Individuels & Collectifs")
    
    # KPIs collectifs
    total_taches_done = sum(v["taches_terminees"] for v in KPI_INDIVIDUEL.values())
    total_taches = sum(v["taches_totales"] for v in KPI_INDIVIDUEL.values())
    satisfaction_moy = np.mean([v["satisfaction"] for v in KPI_INDIVIDUEL.values()])
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Tâches terminées (collectif)", f"{total_taches_done}/{total_taches}", f"{total_taches_done/total_taches*100:.0f}%")
    with c2:
        st.metric("Satisfaction moyenne", f"{satisfaction_moy:.1f}/5")
    with c3:
        total_formation = sum(v["heures_formation"] for v in KPI_INDIVIDUEL.values())
        st.metric("Heures de formation totales", f"{total_formation}h")
    
    st.divider()
    
    # Sélection collaborateur
    personne = st.selectbox("Sélectionner un collaborateur", list(EQUIPE.keys()))
    info = EQUIPE[personne]
    kpi = KPI_INDIVIDUEL[personne]
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**{personne}** — {info['role']} ({info['type']})")
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Jours réalisés / planifiés", f"{kpi['jours_realises']}/{kpi['jours_planifies']}")
            st.metric("Satisfaction", f"{kpi['satisfaction']}/5")
        with c2:
            st.metric("Tâches terminées", f"{kpi['taches_terminees']}/{kpi['taches_totales']}")
            st.metric("Formation", f"{kpi['heures_formation']}h")
    
    with col2:
        # Radar compétences
        comp = info["competences"]
        fig_radar = go.Figure(go.Scatterpolar(
            r=list(comp.values()), theta=list(comp.keys()),
            fill='toself', marker_color="#636EFA", line_color="#636EFA",
            fillcolor="rgba(99,110,250,0.3)"
        ))
        fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                                title=f"Compétences — {personne}", template="plotly_dark",
                                height=350, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_radar, use_container_width=True)
    
    # Comparaison taux de complétion tâches
    fig_comp = go.Figure()
    noms_eq = list(EQUIPE.keys())
    taux = [KPI_INDIVIDUEL[n]["taches_terminees"]/KPI_INDIVIDUEL[n]["taches_totales"]*100 for n in noms_eq]
    fig_comp.add_trace(go.Bar(x=noms_eq, y=taux, marker_color=["#00CC96" if t >= 60 else "#FFA15A" if t >= 40 else "#EF553B" for t in taux],
                              text=[f"{t:.0f}%" for t in taux], textposition="outside"))
    fig_comp.add_hline(y=60, line_dash="dash", line_color="yellow", annotation_text="Objectif 60%")
    fig_comp.update_layout(title="Taux de complétion des tâches par collaborateur", template="plotly_dark",
                           height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)", xaxis_tickangle=-25)
    st.plotly_chart(fig_comp, use_container_width=True)


elif page == "🧠 Compétences & Formation":
    st.markdown("# 🧠 Cartographie des Compétences & Besoins de Formation")
    
    # Heatmap compétences
    all_comps = sorted(set(c for v in EQUIPE.values() for c in v["competences"]))
    matrix = []
    for nom, info in EQUIPE.items():
        row = [info["competences"].get(c, 0) for c in all_comps]
        matrix.append(row)
    
    fig_heat = go.Figure(go.Heatmap(
        z=matrix, x=all_comps, y=list(EQUIPE.keys()),
        colorscale="Viridis", text=matrix, texttemplate="%{text}",
        hovertemplate="Compétence: %{x}<br>Personne: %{y}<br>Niveau: %{z}/10"
    ))
    fig_heat.update_layout(title="Matrice de compétences de l'équipe", template="plotly_dark",
                           height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
    st.plotly_chart(fig_heat, use_container_width=True)
    
    # Besoins de formation identifiés
    st.markdown("### 📚 Besoins de formation identifiés")
    besoins = [
        {"Collaborateur": "Sofia Benmoussa", "Compétence": "MLOps / NLP", "Priorité": "🔴 Haute", "Action": "Formation MLflow + Hugging Face (16h)"},
        {"Collaborateur": "Marc Lefèvre", "Compétence": "Python / ML", "Priorité": "🟡 Moyenne", "Action": "Parcours Scikit-learn avancé (12h)"},
        {"Collaborateur": "Clara Dupont", "Compétence": "Cloud avancé", "Priorité": "🟡 Moyenne", "Action": "Certification AWS ML Specialty (20h)"},
        {"Collaborateur": "Thomas Ricci", "Compétence": "ML/IA", "Priorité": "🟢 Basse", "Action": "Atelier ML pour DevOps (8h)"},
        {"Collaborateur": "Nadia Kessler", "Compétence": "Data Literacy", "Priorité": "🟡 Moyenne", "Action": "Formation interprétation modèles ML (8h)"},
    ]
    st.dataframe(pd.DataFrame(besoins), use_container_width=True, hide_index=True)
    
    # Heures de formation
    fig_form = px.bar(x=list(EQUIPE.keys()),
                      y=[KPI_INDIVIDUEL[n]["heures_formation"] for n in EQUIPE],
                      title="Heures de formation réalisées par collaborateur",
                      color=[KPI_INDIVIDUEL[n]["heures_formation"] for n in EQUIPE],
                      color_continuous_scale="Tealgrn")
    fig_form.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)",
                           xaxis_tickangle=-25)
    st.plotly_chart(fig_form, use_container_width=True)


elif page == "⚠️ Signaux Faibles":
    st.markdown("# ⚠️ Signaux Faibles de Dérive Projet")
    st.markdown("Identification proactive des risques techniques, humains et budgétaires.")
    
    st.divider()
    
    # SIGNAUX ROUGES
    st.markdown("### 🔴 Alertes critiques")
    st.markdown("""
<div class="signal-rouge">
<strong>🔴 BUDGET — CPI = 0.93</strong><br>
Le coût réel dépasse la valeur acquise de 6 500 €. Si la tendance se maintient, l'estimation à terminaison (EAC) atteint <strong>193 500 €</strong>, soit +13 500 € de dépassement. <em>Cause probable : sous-estimation de l'effort d'ingestion de données (phase 1) et surcoût infrastructure cloud.</em>
</div>
<div class="signal-rouge">
<strong>🔴 DÉLAI — Retard cumulé de 12 jours</strong><br>
Les phases 1 et 2 ont accumulé 14 jours de retard. Le SPI de 0.89 indique un rythme insuffisant. <em>Risque : décalage du déploiement en production au-delà du 30 juin.</em>
</div>
""", unsafe_allow_html=True)
    
    # SIGNAUX ORANGE
    st.markdown("### 🟠 Points de vigilance")
    st.markdown("""
<div class="signal-orange">
<strong>🟠 HUMAIN — Charge inégale dans l'équipe</strong><br>
Julien Morel (Data Scientist Sr) affiche un taux de charge de 92%, tandis que Sofia Benmoussa (Junior) est à 55%. Risque de surmenage d'un côté et sous-utilisation de l'autre. <em>Action : redistribuer des tâches de feature engineering vers Sofia avec mentorat.</em>
</div>
<div class="signal-orange">
<strong>🟠 TECHNIQUE — Score qualité du dataset enrichi à 78%</strong><br>
Le livrable "Dataset enrichi" est en dessous du seuil qualité de 80%. Des features présentent des valeurs manquantes mal imputées. <em>Action : sprint correctif de 3 jours planifié.</em>
</div>
<div class="signal-orange">
<strong>🟠 HUMAIN — Satisfaction de Marc Lefèvre à 3.2/5</strong><br>
Score le plus bas de l'équipe. Le Data Analyst exprime un sentiment de décalage entre ses compétences et les attentes ML. <em>Action : formation ciblée + intégration renforcée aux revues de modèle.</em>
</div>
""", unsafe_allow_html=True)
    
    # SIGNAUX VERTS
    st.markdown("### 🟢 Points positifs")
    st.markdown("""
<div class="signal-vert">
<strong>🟢 TECHNIQUE — Modèle baseline performant (AUC = 0.82)</strong><br>
Le premier modèle Logistic Regression dépasse l'objectif initial (AUC > 0.78). Le XGBoost en cours promet un gain supplémentaire.
</div>
<div class="signal-vert">
<strong>🟢 COLLECTIF — 96h de formation cumulées</strong><br>
L'équipe investit dans sa montée en compétences, au-delà de l'objectif de 70h à mi-projet.
</div>
""", unsafe_allow_html=True)
    
    # Matrice risques
    st.markdown("### 🎯 Matrice des risques")
    risques = pd.DataFrame({
        "Risque": ["Dépassement budget >10%", "Retard déploiement", "Turnover collaborateur", "Qualité données insuffisante", "Rejet modèle par métier"],
        "Type": ["Budgétaire", "Délai", "Humain", "Technique", "Métier"],
        "Probabilité": [0.7, 0.6, 0.3, 0.4, 0.25],
        "Impact": [0.8, 0.9, 0.7, 0.8, 0.6],
    })
    risques["Criticité"] = risques["Probabilité"] * risques["Impact"]
    
    fig_risk = px.scatter(risques, x="Probabilité", y="Impact", size="Criticité", color="Type",
                          text="Risque", title="Matrice Probabilité × Impact",
                          size_max=40, color_discrete_sequence=["#EF553B", "#636EFA", "#FFA15A", "#00CC96", "#AB63FA"])
    fig_risk.update_traces(textposition="top center", textfont_size=10)
    fig_risk.update_layout(template="plotly_dark", height=450, xaxis=dict(range=[0,1]), yaxis=dict(range=[0,1]),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(26,26,46,0.8)")
    st.plotly_chart(fig_risk, use_container_width=True)
