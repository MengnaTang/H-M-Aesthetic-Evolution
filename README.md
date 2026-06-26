# H&M Aesthetic Evolution

**How fashion preferences drift from colourful patterns to minimalist staples – revealed through one year of purchase sequences.**

## Overview

Using 1M+ users and 1M+ articles from the H&M Personalized Fashion dataset, this project:

- Defines five objective aesthetic dimensions (colour saturation, pattern, structure, fashion level, price tier)
- Discovers three latent style states via Gaussian Mixture Models
- Quantifies aesthetic transitions and reveals a structural “downgrade” towards budget basics
- Detects life‑stage shifts (maternity, office) through purchase changes
- Builds a Streamlit dashboard and an A/B experiment design to translate insights into action

## Notebook Summary

| Notebook | Techniques & Models | Key Results |
|----------|-------------------|-------------|
| **01 – Data Preparation & EDA** | Pandas, Matplotlib, Seaborn, SQLite | Data cleaned, purchase sequences built, temporal & product insights revealed |
| **02 – Feature Engineering** | Keyword mapping, TF‑IDF, custom scoring rules | Five aesthetic dimensions quantified for every article |
| **03 – Style State Modeling** | GMM clustering, transition matrices, seasonal analysis | Three style states discovered; migration patterns and seasonality characterised |
| **04 – Sequence Prediction & Life‑Stage Detection** | LSTM, PyTorch, rule‑based event detection | Next‑colour prediction baseline; maternity & office shifts quantified |
| **05 – Dashboard & Experiment Design** | Streamlit, Matplotlib, Statsmodels | Interactive dashboard with radar, line, and transition charts; sample size calculation for A/B test |

## Key Findings

- **Three style states** – Budget Basics (largest user base), Minimalist Quality (season‑proof, loyal), Pattern Trendy (highest transaction volume) – explain 100% of users.
- **Pattern Trendy** drives ~50% of all purchases in every season, disproving the assumption that basics dominate summer.
- **Style transitions** are dominated by users moving toward Budget Basics, yet Minimalist Quality shows the strongest retention, especially in autumn/winter.
- **Life‑stage events** (maternity, office) sharply increase structural complexity and price, with office adoption also reducing pattern complexity.

## Tech Stack

Python, Pandas, NumPy, Scikit‑learn, SciPy, Matplotlib, Seaborn, Streamlit, PyTorch, Statsmodels

## How to Run

1. Clone the repository
   ```bash
   git clone https://github.com/MengnaTang/hm-aesthetic-evolution.git
   cd hm-aesthetic-evolution

2. Install dependencies
   ```
   pip install -r requirements.txt
   ```

3. Place the H&M Personalized Fashion dataset (`articles_hm.csv`, `customer_hm.csv`, `transactions_hm.csv`) into `data/raw/`.(Dataset available on [Kaggle](https://www.kaggle.com/datasets/sohyunjun0401/h-and-m-personalized-fashion-data))

4. Run Jupyter notebooks in order (01 → 05) to regenerate processed data, style states, and dashboard data files.

5. Launch the dashboard
   ```bash
   streamlit run app.py
   ```
   
## Repository Structure

```mermaid
graph TD
    root(hm-aesthetic-evolution)

    root --> data[data/]
    root --> notebooks[notebooks/]
    root --> outputs[outputs/]
    root --> app.py
    root --> requirements.txt
    root --> README.md

    data --> raw[raw/<br/>original CSVs]
    data --> processed[processed/<br/>features, states, counts]

    notebooks --> nb01[01_data_preparation_and_eda.ipynb]
    notebooks --> nb02[02_feature_engineering.ipynb]
    notebooks --> nb03[03_style_state_modeling.ipynb]
    notebooks --> nb04[04_sequence_prediction.ipynb]
    notebooks --> nb05[05_dashboard_and_experiment_design.ipynb]

    outputs --> figs[figures/<br/>saved charts]

    classDef cyanBox fill:#E0F2F1,stroke:#00838F,stroke-width:2px,rx:10
    class root,data,raw,processed,notebooks,nb01,nb02,nb03,nb04,nb05,outputs,figs,app.py,requirements.txt,README.md cyanBox
```

## Repository Structure

- **hm-aesthetic-evolution/**
  - **data/**
    - `raw/` – original CSV files
    - `processed/` – cleaned features, user states, aggregated counts
  - **notebooks/**
    - `01_data_preparation_and_eda.ipynb`
    - `02_feature_engineering.ipynb`
    - `03_style_state_modeling.ipynb`
    - `04_sequence_prediction.ipynb`
    - `05_dashboard_and_experiment_design.ipynb`
  - **outputs/**
    - `figures/` – saved charts
  - `app.py` – Streamlit dashboard
  - `requirements.txt`
  - `README.md`
 
    
## Credits

- Dataset: H&M Personalized Fashion Recommendations (Kaggle)

- Analysis & dashboard: personal project for data science portfolio
