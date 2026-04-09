# 📊 Pilotage d'un Projet IA — Prédiction du Churn Télécom

## 🎯 Scénario du projet

**Client** : TélécomPlus, opérateur télécom français (2,3M d'abonnés)  
**Problématique** : Taux de churn mensuel de 4,2% (vs 2,8% marché). Perte estimée : 8M€/an.  
**Objectif** : Développer un modèle de Machine Learning capable de prédire les clients à risque de churn à 30 jours, pour permettre au service rétention de les contacter proactivement. Cible : réduire le churn de 15% en 6 mois post-déploiement.

**Durée** : 6 mois (janvier → juin 2026)  
**Budget** : 180 000 €  
**Méthodologie** : Agile (sprints de 2 semaines)

---

## 👥 Équipe projet (7 membres)

| Nom | Rôle | Type | TJ (€) |
|-----|------|------|---------|
| **Anis Menaa** | Chef de Projet IA | Management | 650 |
| **Clara Dupont** | Data Engineer | Technique | 550 |
| **Julien Morel** | Data Scientist Senior | Technique | 600 |
| **Sofia Benmoussa** | Data Scientist Junior | Technique | 400 |
| **Marc Lefèvre** | Data Analyst | Métier | 450 |
| **Nadia Kessler** | Product Owner | Métier | 500 |
| **Thomas Ricci** | MLOps Engineer | Technique | 580 |

---

## 📅 Phases du projet

1. **Cadrage & Données** (S1–S5) — Recueil des besoins, audit données CRM/billing, pipeline d'ingestion
2. **Exploration & Feature Engineering** (S6–S10) — EDA, création de features comportementales, nettoyage
3. **Modélisation** (S11–S16) — Entraînement baseline, XGBoost, tuning hyperparamètres
4. **Évaluation & Optimisation** (S16–S19) — Benchmark, tests A/B, validation métier
5. **Déploiement & MLOps** (S19–S23) — API FastAPI, CI/CD, monitoring, dashboard métier
6. **Recette & Transfert** (S23–S26) — Tests utilisateurs, documentation, formation équipe métier

---

## 🚀 Lancement du dashboard

```bash
pip install -r requirements.txt
streamlit run app.py
```

Pour déployer sur Streamlit Cloud :
1. Pusher le repo sur GitHub
2. Aller sur https://share.streamlit.io
3. Connecter le repo et sélectionner `app.py`

---

## 📊 Pages du Dashboard

| Page | Contenu |
|------|---------|
| Vue d'ensemble | Métriques clés, EVM, avancement par phase, équipe |
| Suivi Budgétaire | CPI, SPI, EAC, budget par phase, répartition coûts |
| Délais & Planning | Gantt interactif, analyse des retards |
| Livrables & Qualité | Suivi des 10 livrables, scores qualité |
| KPIs Individuels | Performance par collaborateur, radar compétences |
| Compétences & Formation | Heatmap compétences, besoins de formation |
| Signaux Faibles | Alertes dérive (budget, délai, humain, technique), matrice des risques |
