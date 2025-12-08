# 📊 Solution Business Intelligence - Northwind Traders

## 📝 Description du Projet

Ce projet implémente une **solution complète de Business Intelligence (BI)** pour analyser les données d'import/export de la société fictive **Northwind Traders**. 

### Objectif Principal
Créer un système BI unifié à partir de **sources de données hétérogènes** :
- **SQL Server** : Base de données Northwind originale
- **Microsoft Access** : Base Northwind_2012.accdb

---

## 🎯 Indicateurs Clés (KPIs)

| KPI | Description |
|-----|-------------|
| **Commandes Livrées** | Nombre de commandes avec date d'expédition |
| **Commandes Non Livrées** | Nombre de commandes en attente |
| **Chiffre d'Affaires** | Revenu total calculé |
| **Taux de Livraison** | Pourcentage de commandes livrées |

### Axes d'Analyse
1. **Axe Client** : ID, Nom, Ville, Pays
2. **Axe Employé** : ID, Nom, Responsable des commandes
3. **Axe Temporel** : Format Mois-Année (YYYY-MM)

---

## 🚀 Guide d'Exécution

### Étape 1 : Prérequis

#### Logiciels Requis
- **Python 3.8+** ([Télécharger](https://www.python.org/downloads/))
- **SQL Server Express** avec la base Northwind installée
- **Microsoft Access Driver** (inclus avec Office)

#### Bibliothèques Python
```bash
pip install pandas streamlit plotly pyodbc fastparquet scipy scikit-learn sqlalchemy
```

Ou via le fichier requirements :
```bash
pip install -r requirements.txt
```

---

### Étape 2 : Configuration de la Base de Données

#### 2.1 Installer la base Northwind sur SQL Server
```sql
-- Exécuter le script SQL fourni
-- Chemin : data/raw/instnwnd.sql
```

#### 2.2 Vérifier le fichier Access
Le fichier `data/raw/Northwind_2012.accdb` doit être présent.

#### 2.3 Configurer la connexion (si nécessaire)
Modifier le fichier `scripts/etl.py`, section Configuration :

```python
# Ligne 43-48 : Configuration SQL Server
SQL_SERVER = {
    'SERVER': r'VOTRE_SERVEUR\INSTANCE',  # Ex: LAPTOP\SQLEXPRESS
    'DATABASE': 'Northwind',
    'DRIVER': '{ODBC Driver 17 for SQL Server}',
    'Trusted_Connection': 'yes'
}
```

---

### Étape 3 : Exécution du Pipeline ETL

```bash
cd scripts
python etl.py
```

#### Résultat Attendu
```
================================================================================
🚀 STARTING ETL PIPELINE - GLOBAL NORTHWIND
================================================================================

📡 Testing Connections
✅ [SQL Server] Connection successful
✅ [Access] Connection successful

PHASE 1: EXTRACTION
✅ [SQL Server] Extracted 11 tables
✅ [Access] Extracted 7 tables

PHASE 2: TRANSFORMATION & HOMOGENIZATION
✅ Transformation completed: 12 tables

PHASE 3: LOADING
✅ Saved 12 tables to data/Global_Northwind

✅ ETL PIPELINE COMPLETED SUCCESSFULLY
```

#### Fichiers Générés
- `data/Global_Northwind/fact_orders.parquet` - Table de faits
- `data/Global_Northwind/fact_orders.csv` - Version CSV
- `data/Global_Northwind/*.parquet` - Tables de dimensions

---

### Étape 4 : Lancement du Tableau de Bord

```bash
# Depuis la racine du projet
streamlit run app.py
```

Le tableau de bord s'ouvre automatiquement à : **http://localhost:8501**

---

## 📂 Structure du Projet

```
Projet_BI/
│
├── 📄 app.py                           # Dashboard Streamlit principal
├── 📄 README.md                        # Ce fichier
├── 📄 requirements.txt                 # Dépendances Python
│
├── 📁 data/
│   ├── 📁 raw/                         # Sources de données brutes
│   │   ├── instnwnd.sql               # Script SQL Server Northwind
│   │   └── Northwind_2012.accdb       # Base Access
│   │
│   └── 📁 Global_Northwind/            # Data Warehouse unifié
│       ├── fact_orders.parquet        # Table de faits (principale)
│       ├── fact_orders.csv            # Export CSV
│       ├── customers.parquet          # Dimension Clients
│       ├── employees.parquet          # Dimension Employés
│       └── ...                        # Autres dimensions
│
├── 📁 scripts/
│   ├── etl.py                         # Pipeline ETL principal
│   ├── transformations.py             # Transformations avancées
│   ├── create_dw.sql                  # Script création Data Warehouse
│   └── 📁 logs/                       # Journaux d'exécution
│
└── 📁 reports/
    └── rapport_technique.md           # Documentation technique
```

---

## 🔧 Dépannage

### Erreur de connexion SQL Server
```
❌ SQL Server connection failed
```
**Solution** :
1. Vérifier que SQL Server est démarré
2. Vérifier le nom du serveur dans `etl.py`
3. Tester la connexion : `sqlcmd -S SERVEUR\INSTANCE -E`

### Erreur de connexion Access
```
⚠️ [Access] Connection failed
```
**Solution** :
1. Installer Microsoft Access Database Engine 2016
2. Vérifier le chemin du fichier `.accdb`

### Le dashboard ne charge pas les données
```
❌ Data file not found
```
**Solution** :
1. Exécuter d'abord le pipeline ETL : `python scripts/etl.py`
2. Vérifier que `data/Global_Northwind/fact_orders.parquet` existe

---

## 📊 Reproduire les Résultats

Pour reproduire exactement les résultats :

```bash
# 1. Cloner le projet
git clone <url_du_projet>
cd Projet_BI

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Exécuter l'ETL (si accès aux BDD)
python scripts/etl.py

# 4. Lancer le dashboard
streamlit run app.py
```

> **Note** : Si vous n'avez pas accès aux bases de données sources, les fichiers transformés sont déjà inclus dans `data/Global_Northwind/`.

---

## 🛠️ Technologies Utilisées

| Composant | Technologie | Justification |
|-----------|-------------|---------------|
| **ETL** | Python (Pandas) | Flexibilité et puissance de traitement |
| **Visualisation** | Streamlit + Plotly | Interactivité et rapidité de développement |
| **Stockage** | Apache Parquet | Performance et compression optimales |
| **Sources** | SQL Server + Access | Hétérogénéité simulée |

---

## 👥 Auteurs

**Équipe ING3 Sécu** - Projet Business Intelligence

**Version** : 6.3 Final  
**Date** : Décembre 2025
