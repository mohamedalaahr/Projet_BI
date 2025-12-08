# استبدل محتوى transformations.py بالكود التالي

"""
Advanced Data Transformations & Analytics - Enterprise Edition
================================================================
Comprehensive analytics engine with advanced metrics, predictive insights, and optimization

Features:
- Multi-dimensional customer analytics with RFM analysis
- Advanced sales performance metrics with benchmarking
- Time series analysis with forecasting and seasonality detection
- Predictive analytics and machine learning integration
- Quality scoring and data profiling
- Automated insight generation with confidence scores

Author: ING3 Sécu - Business Intelligence
Date: 2025
Version: 2.0 Enterprise
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union, Any
import logging
from datetime import datetime, timedelta
import json
from dataclasses import dataclass, field
from scipy import stats
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

# Initialize logger
logger = logging.getLogger(__name__)

# ============================================================================
# ADVANCED ANALYTICS DATA STRUCTURES
# ============================================================================

@dataclass
class CustomerSegment:
    """Advanced customer segment definition"""
    segment_name: str
    customer_count: int
    avg_revenue: float
    avg_orders: float
    revenue_percentage: float
    characteristics: List[str] = field(default_factory=list)
    churn_risk: float = 0.0
    growth_potential: float = 0.0

@dataclass
class RFMScore:
    """RFM (Recency, Frequency, Monetary) score for customer analysis"""
    customer_id: str
    recency_score: int
    frequency_score: int
    monetary_score: int
    rfm_score: int
    segment: str

@dataclass
class SalesPerformanceMetrics:
    """Comprehensive sales performance metrics"""
    employee_name: str
    total_revenue: float
    total_orders: int
    avg_order_value: float
    delivery_rate: float
    customer_satisfaction: float
    performance_score: float
    rank: int = 0
    efficiency_ratio: float = 0.0
    growth_rate: float = 0.0

@dataclass
class TrendAnalysis:
    """Advanced trend analysis with forecasting"""
    metric_name: str
    trend_direction: str  # 'increasing', 'decreasing', 'stable'
    trend_strength: float  # 0-1
    seasonal_pattern: bool
    forecast_values: List[float] = field(default_factory=list)
    confidence_interval: Tuple[float, float] = (0.0, 0.0)
    seasonality_strength: float = 0.0
    forecast_accuracy: float = 0.0

@dataclass
class PredictiveInsight:
    """Predictive insight with confidence and impact assessment"""
    insight_type: str
    description: str
    confidence_score: float
    impact_level: str  # 'high', 'medium', 'low'
    recommended_action: str
    supporting_data: Dict[str, Any] = field(default_factory=dict)
    business_value: float = 0.0
    implementation_effort: str = 'medium'

# ============================================================================
# ADVANCED CUSTOMER ANALYTICS ENGINE
# ============================================================================

class AdvancedCustomerAnalytics:
    """Enterprise-grade customer analytics with RFM and predictive modeling"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.rfm_encoder = LabelEncoder()
        self.customer_segments = {}
        self.clv_model = None
    
    def analyze_customers_comprehensive(self, fact_table: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive customer analysis with RFM, segmentation, and CLV"""
        logger.info("👥 Starting comprehensive customer analytics")
        
        customer_col = self._get_customer_column(fact_table)
        
        analysis_results = {
            'basic_metrics': self._calculate_basic_customer_metrics(fact_table, customer_col),
            'rfm_analysis': self._perform_rfm_analysis(fact_table, customer_col),
            'segmentation': self._perform_advanced_segmentation(fact_table, customer_col),
            'lifetime_value': self._calculate_advanced_clv(fact_table, customer_col),
            'retention_analysis': self._analyze_customer_retention(fact_table, customer_col),
            'churn_prediction': self._predict_customer_churn(fact_table, customer_col),
            'predictive_insights': self._generate_customer_insights(fact_table, customer_col)
        }
        
        logger.info("✅ Customer analytics completed successfully")
        return analysis_results
    
    def _get_customer_column(self, df: pd.DataFrame) -> str:
        """Get customer column name with fallback"""
        return 'CustomerName' if 'CustomerName' in df.columns else 'CustomerID'
    
    def _calculate_basic_customer_metrics(self, df: pd.DataFrame, customer_col: str) -> Dict[str, Any]:
        """Calculate comprehensive basic customer metrics"""
        logger.info("📊 Calculating basic customer metrics")
        
        customer_metrics = df.groupby(customer_col).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean(),
            'OrderDate': ['min', 'max'],
            'IsDelivered': 'sum'
        }).round(2)
        
        customer_metrics.columns = ['Orders', 'Revenue', 'DeliveryRate', 'FirstOrder', 'LastOrder', 'DeliveredOrders']
        
        # Calculate additional metrics
        customer_metrics['AvgOrderValue'] = customer_metrics['Revenue'] / customer_metrics['Orders']
        customer_metrics['OrderFrequency'] = (customer_metrics['LastOrder'] - customer_metrics['FirstOrder']).dt.days / customer_metrics['Orders']
        customer_metrics['CustomerLifespan'] = (customer_metrics['LastOrder'] - customer_metrics['FirstOrder']).dt.days
        customer_metrics['RepeatPurchaseRate'] = (customer_metrics['Orders'] > 1).astype(int)
        
        # Customer value tiers
        customer_metrics['ValueTier'] = pd.cut(
            customer_metrics['Revenue'],
            bins=[0, 500, 2000, 10000, float('inf')],
            labels=['Bronze', 'Silver', 'Gold', 'Platinum']
        )
        
        # Activity status
        last_order_date = df['OrderDate'].max()
        customer_metrics['ActivityStatus'] = pd.cut(
            (last_order_date - customer_metrics['LastOrder']).dt.days,
            bins=[0, 30, 90, 180, float('inf')],
            labels=['Active', 'Recent', 'At Risk', 'Inactive']
        )
        
        return {
            'total_customers': len(customer_metrics),
            'avg_revenue_per_customer': customer_metrics['Revenue'].mean(),
            'avg_orders_per_customer': customer_metrics['Orders'].mean(),
            'avg_delivery_rate': customer_metrics['DeliveryRate'].mean(),
            'repeat_customer_rate': customer_metrics['RepeatPurchaseRate'].mean(),
            'customer_lifespan_avg': customer_metrics['CustomerLifespan'].mean(),
            'value_tier_distribution': customer_metrics['ValueTier'].value_counts().to_dict(),
            'activity_status_distribution': customer_metrics['ActivityStatus'].value_counts().to_dict(),
            'top_customers': customer_metrics.nlargest(10, 'Revenue').to_dict('index'),
            'bottom_customers': customer_metrics.nsmallest(10, 'Revenue').to_dict('index')
        }
    
    def _perform_rfm_analysis(self, df: pd.DataFrame, customer_col: str) -> Dict[str, Any]:
        """Perform advanced RFM (Recency, Frequency, Monetary) analysis"""
        logger.info("🎯 Performing RFM analysis")
        
        # Calculate RFM values
        current_date = df['OrderDate'].max()
        
        rfm = df.groupby(customer_col).agg({
            'OrderDate': lambda x: (current_date - x.max()).days,  # Recency
            'OrderID': 'nunique',  # Frequency
            'ExtendedPrice': 'sum'  # Monetary
        }).reset_index()
        
        rfm.columns = [customer_col, 'Recency', 'Frequency', 'Monetary']
        
        # Calculate RFM scores (1-5 scale)
        rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1])
        rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
        rfm['M_Score'] = pd.qcut(rfm['Monetary'], 5, labels=[1, 2, 3, 4, 5])
        
        # Convert to numeric
        rfm['R_Score'] = rfm['R_Score'].astype(int)
        rfm['F_Score'] = rfm['F_Score'].astype(int)
        rfm['M_Score'] = rfm['M_Score'].astype(int)
        
        # Calculate RFM score
        rfm['RFM_Score'] = rfm['R_Score'] * 100 + rfm['F_Score'] * 10 + rfm['M_Score']
        
        # Segment customers based on RFM
        def segment_customers(row):
            if row['R_Score'] >= 4 and row['F_Score'] >= 4 and row['M_Score'] >= 4:
                return 'Champions'
            elif row['R_Score'] >= 3 and row['F_Score'] >= 3 and row['M_Score'] >= 3:
                return 'Loyal Customers'
            elif row['R_Score'] >= 4 and row['F_Score'] <= 2:
                return 'New Customers'
            elif row['R_Score'] <= 2 and row['F_Score'] >= 3:
                return 'At Risk'
            elif row['R_Score'] <= 2 and row['F_Score'] <= 2:
                return 'Lost'
            else:
                return 'Potential Loyalists'
        
        rfm['Segment'] = rfm.apply(segment_customers, axis=1)
        
        # Create RFM objects for detailed analysis
        rfm_scores = []
        for _, row in rfm.iterrows():
            rfm_score = RFMScore(
                customer_id=row[customer_col],
                recency_score=row['R_Score'],
                frequency_score=row['F_Score'],
                monetary_score=row['M_Score'],
                rfm_score=row['RFM_Score'],
                segment=row['Segment']
            )
            rfm_scores.append(rfm_score)
        
        return {
            'rfm_table': rfm,
            'rfm_scores': rfm_scores,
            'segment_distribution': rfm['Segment'].value_counts().to_dict(),
            'avg_recency': rfm['Recency'].mean(),
            'avg_frequency': rfm['Frequency'].mean(),
            'avg_monetary': rfm['Monetary'].mean(),
            'segment_characteristics': self._analyze_rfm_segments(rfm)
        }
    
    def _analyze_rfm_segments(self, rfm_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
        """Analyze characteristics of each RFM segment"""
        segment_analysis = {}
        
        for segment in rfm_df['Segment'].unique():
            segment_data = rfm_df[rfm_df['Segment'] == segment]
            
            segment_analysis[segment] = {
                'count': len(segment_data),
                'avg_recency': segment_data['Recency'].mean(),
                'avg_frequency': segment_data['Frequency'].mean(),
                'avg_monetary': segment_data['Monetary'].mean(),
                'revenue_share': (segment_data['Monetary'].sum() / rfm_df['Monetary'].sum()) * 100
            }
        
        return segment_analysis
    
    def _perform_advanced_segmentation(self, df: pd.DataFrame, customer_col: str) -> List[CustomerSegment]:
        """Advanced customer segmentation using clustering and behavioral analysis"""
        logger.info("🎯 Performing advanced customer segmentation")
        
        # Prepare customer features
        customer_features = df.groupby(customer_col).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'OrderDate': lambda x: (x.max() - x.min()).days,
            'DeliveryStatus': lambda x: (x == 'Livrée').mean(),
            'IsDelivered': 'sum',
            'Discount': 'mean' if 'Discount' in df.columns else lambda x: 0
        }).fillna(0)
        
        customer_features.columns = ['Frequency', 'Monetary', 'Recency', 'DeliveryRate', 'DeliveredOrders', 'AvgDiscount']
        
        # Calculate additional features
        customer_features['AvgOrderValue'] = customer_features['Monetary'] / customer_features['Frequency']
        
        # تنظيف البيانات - معالجة القيم اللانهائية والقيم الشاذة
        # استبدال inf و -inf بـ NaN ثم بالقيمة 0
        customer_features = customer_features.replace([np.inf, -np.inf], np.nan)
        customer_features = customer_features.fillna(0)
        
        # Calculate OrderFrequency with protection against division by zero
        customer_features['OrderFrequency'] = np.where(
            customer_features['Frequency'] > 0,
            customer_features['Recency'] / customer_features['Frequency'],
            0
        )
        
        # Calculate LoyaltyScore with protection against division by zero
        customer_features['LoyaltyScore'] = np.where(
            customer_features['Recency'] > 0,
            (customer_features['Frequency'] * customer_features['DeliveryRate']) / customer_features['Recency'],
            0
        )
        
        # تنظيف البيانات مرة أخرى بعد الحسابات
        customer_features = customer_features.replace([np.inf, -np.inf], np.nan)
        customer_features = customer_features.fillna(0)
        
        # معالجة القيم الشاذة جداً باستخدام winsorization
        feature_cols = ['Frequency', 'Monetary', 'Recency', 'DeliveryRate', 'AvgOrderValue', 'LoyaltyScore']
        
        for col in feature_cols:
            if col in customer_features.columns:
                # Cap values at 99th percentile to handle outliers
                upper_limit = customer_features[col].quantile(0.99)
                customer_features[col] = customer_features[col].clip(upper=upper_limit)
        
        # Prepare for clustering
        features_for_clustering = customer_features[feature_cols].copy()
        
        # التحقق من وجود قيم صالحة
        if features_for_clustering.isnull().all().all():
            logger.warning("⚠️ All features are null, using simple segmentation")
            return self._simple_segmentation_fallback(customer_features)
        
        # Fill any remaining NaNs with 0
        features_for_clustering = features_for_clustering.fillna(0)
        
        # التحقق من وجود بيانات كافية للتجميع
        if len(features_for_clustering) < 3:
            logger.warning("⚠️ Not enough customers for clustering, using simple segmentation")
            return self._simple_segmentation_fallback(customer_features)
        
        try:
            # Standardize features
            features_scaled = self.scaler.fit_transform(features_for_clustering)
            
            # التحقق من وجود قيم لا نهائية بعد التوحيد
            if not np.all(np.isfinite(features_scaled)):
                logger.warning("⚠️ Non-finite values after scaling, using robust scaling")
                # استخدام طريقة أكثر قوة
                features_scaled = np.nan_to_num(features_scaled, nan=0.0, posinf=0.0, neginf=0.0)
            
            # Find optimal number of clusters
            optimal_k = self._find_optimal_clusters(features_scaled)
            
            # Perform clustering
            kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(features_scaled)
            
            customer_features['Cluster'] = cluster_labels
            
        except Exception as e:
            logger.error(f"❌ Clustering failed: {e}")
            logger.info("📊 Falling back to simple segmentation")
            return self._simple_segmentation_fallback(customer_features)
        
        # Analyze and name segments
        segments = []
        total_revenue = customer_features['Monetary'].sum()
        
        if total_revenue == 0:
            total_revenue = 1  # Avoid division by zero
        
        for cluster_id in range(optimal_k):
            cluster_data = customer_features[customer_features['Cluster'] == cluster_id]
            
            if len(cluster_data) == 0:
                continue
            
            # Determine segment characteristics
            avg_freq = cluster_data['Frequency'].mean()
            avg_monetary = cluster_data['Monetary'].mean()
            avg_recency = cluster_data['Recency'].mean()
            avg_delivery = cluster_data['DeliveryRate'].mean()
            
            # Segment naming logic
            if avg_freq > 10 and avg_monetary > 5000 and avg_delivery > 0.9:
                segment_name = "VIP Champions"
                characteristics = ["High frequency", "High value", "Excellent delivery", "Very loyal"]
                churn_risk = 0.05
                growth_potential = 0.3
            elif avg_freq > 5 and avg_monetary > 2000 and avg_delivery > 0.8:
                segment_name = "Loyal Customers"
                characteristics = ["Regular purchases", "Good value", "Reliable delivery"]
                churn_risk = 0.15
                growth_potential = 0.5
            elif avg_freq <= 2 and avg_monetary > 1000:
                segment_name = "High-Value New Customers"
                characteristics = ["New but valuable", "High potential", "Need nurturing"]
                churn_risk = 0.25
                growth_potential = 0.8
            elif avg_freq <= 2 and avg_monetary <= 500:
                segment_name = "Occasional Buyers"
                characteristics = ["Infrequent", "Low value", "Price sensitive"]
                churn_risk = 0.6
                growth_potential = 0.4
            elif avg_recency > 180 and avg_freq > 3:
                segment_name = "Dormant Customers"
                characteristics = ["Previously active", "At risk", "Reactivation needed"]
                churn_risk = 0.8
                growth_potential = 0.6
            else:
                segment_name = f"Segment {cluster_id + 1}"
                characteristics = ["Mixed behavior", "Needs further analysis"]
                churn_risk = 0.4
                growth_potential = 0.5
            
            segment = CustomerSegment(
                segment_name=segment_name,
                customer_count=len(cluster_data),
                avg_revenue=avg_monetary,
                avg_orders=avg_freq,
                revenue_percentage=(cluster_data['Monetary'].sum() / total_revenue) * 100,
                characteristics=characteristics,
                churn_risk=churn_risk,
                growth_potential=growth_potential
            )
            segments.append(segment)
        
        logger.info(f"   Created {len(segments)} customer segments")
        return segments

    def _simple_segmentation_fallback(self, customer_features: pd.DataFrame) -> List[CustomerSegment]:
        """Simple segmentation fallback when clustering fails"""
        logger.info("📊 Using simple rule-based segmentation")
        
        segments = []
        total_revenue = customer_features['Monetary'].sum()
        
        if total_revenue == 0:
            total_revenue = 1
        
        # Simple revenue-based segmentation
        customer_features['SimpleSegment'] = pd.cut(
            customer_features['Monetary'],
            bins=[0, 500, 2000, 10000, float('inf')],
            labels=['Bronze', 'Silver', 'Gold', 'Platinum']
        )
        
        for segment_name in ['Bronze', 'Silver', 'Gold', 'Platinum']:
            segment_data = customer_features[customer_features['SimpleSegment'] == segment_name]
            
            if len(segment_data) == 0:
                continue
            
            characteristics = []
            if segment_name == 'Platinum':
                characteristics = ["Highest value", "VIP treatment needed"]
                churn_risk = 0.1
                growth_potential = 0.3
            elif segment_name == 'Gold':
                characteristics = ["High value", "Key customers"]
                churn_risk = 0.2
                growth_potential = 0.5
            elif segment_name == 'Silver':
                characteristics = ["Medium value", "Growth potential"]
                churn_risk = 0.4
                growth_potential = 0.7
            else:
                characteristics = ["Lower value", "Nurturing needed"]
                churn_risk = 0.6
                growth_potential = 0.8
            
            segment = CustomerSegment(
                segment_name=segment_name,
                customer_count=len(segment_data),
                avg_revenue=segment_data['Monetary'].mean(),
                avg_orders=segment_data['Frequency'].mean(),
                revenue_percentage=(segment_data['Monetary'].sum() / total_revenue) * 100,
                characteristics=characteristics,
                churn_risk=churn_risk,
                growth_potential=growth_potential
            )
            segments.append(segment)
        
        return segments
    
    def _find_optimal_clusters(self, features: np.ndarray, max_k: int = 10) -> int:
        """Find optimal number of clusters using elbow method and silhouette score"""
        silhouette_scores = []
        inertias = []
        
        for k in range(2, min(max_k + 1, len(features))):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(features)
            
            silhouette_avg = silhouette_score(features, labels)
            silhouette_scores.append(silhouette_avg)
            inertias.append(kmeans.inertia_)
        
        # Find optimal k using silhouette score
        optimal_k = np.argmax(silhouette_scores) + 2
        
        return optimal_k
    
    def _calculate_advanced_clv(self, df: pd.DataFrame, customer_col: str) -> Dict[str, Any]:
        """Calculate advanced Customer Lifetime Value with predictive modeling"""
        logger.info("💰 Calculating advanced Customer Lifetime Value")
        
        # Calculate historical CLV
        customer_clv = df.groupby(customer_col).agg({
            'ExtendedPrice': 'sum',
            'OrderID': 'nunique',
            'OrderDate': ['min', 'max'],
            'DeliveryStatus': lambda x: (x == 'Livrée').mean()
        })
        
        customer_clv.columns = ['TotalRevenue', 'TotalOrders', 'FirstOrder', 'LastOrder', 'DeliveryRate']
        
        # Calculate customer lifespan
        customer_clv['LifespanDays'] = (customer_clv['LastOrder'] - customer_clv['FirstOrder']).dt.days
        customer_clv['LifespanYears'] = customer_clv['LifespanDays'] / 365.25
        customer_clv['LifespanYears'] = customer_clv['LifespanYears'].fillna(1)  # Avoid division by zero
        
        # Calculate average order value and purchase frequency
        customer_clv['AvgOrderValue'] = customer_clv['TotalRevenue'] / customer_clv['TotalOrders']
        customer_clv['PurchaseFrequency'] = customer_clv['TotalOrders'] / customer_clv['LifespanYears']
        
        # Calculate historical CLV
        customer_clv['HistoricalCLV'] = customer_clv['AvgOrderValue'] * customer_clv['PurchaseFrequency'] * customer_clv['LifespanYears']
        
        # Predictive CLV using simplified model
        avg_lifespan = customer_clv['LifespanYears'].mean()
        avg_purchase_freq = customer_clv['PurchaseFrequency'].mean()
        
        # Predict future CLV (3 years)
        customer_clv['PredictedCLV_3Y'] = customer_clv['AvgOrderValue'] * avg_purchase_freq * 3
        
        # Calculate CLV score (0-100)
        max_clv = customer_clv['HistoricalCLV'].max()
        customer_clv['CLV_Score'] = (customer_clv['HistoricalCLV'] / max_clv * 100).round(0)
        
        # CLV tiers
        customer_clv['CLV_Tier'] = pd.cut(
            customer_clv['HistoricalCLV'],
            bins=[0, 500, 2000, 10000, float('inf')],
            labels=['Low', 'Medium', 'High', 'Premium']
        )
        
        return {
            'clv_table': customer_clv,
            'avg_historical_clv': customer_clv['HistoricalCLV'].mean(),
            'avg_predicted_clv': customer_clv['PredictedCLV_3Y'].mean(),
            'total_clv': customer_clv['HistoricalCLV'].sum(),
            'clv_distribution': customer_clv['CLV_Tier'].value_counts().to_dict(),
            'top_clv_customers': customer_clv.nlargest(10, 'HistoricalCLV').to_dict('index'),
            'clv_insights': self._generate_clv_insights(customer_clv)
        }
    
    def _generate_clv_insights(self, clv_df: pd.DataFrame) -> List[str]:
        """Generate insights from CLV analysis"""
        insights = []
        
        # High-value customers concentration
        top_10_percent = int(len(clv_df) * 0.1)
        top_10_revenue = clv_df.nlargest(top_10_percent, 'HistoricalCLV')['HistoricalCLV'].sum()
        total_revenue = clv_df['HistoricalCLV'].sum()
        concentration = (top_10_revenue / total_revenue) * 100
        
        if concentration > 60:
            insights.append(f"Pareto Principle: Top 10% of customers generate {concentration:.1f}% of revenue")
        
        # CLV variation
        clv_std = clv_df['HistoricalCLV'].std()
        clv_mean = clv_df['HistoricalCLV'].mean()
        cv = (clv_std / clv_mean) * 100  # Coefficient of variation
        
        if cv > 100:
            insights.append("High CLV variation indicates diverse customer base with different value levels")
        elif cv < 50:
            insights.append("Low CLV variation suggests consistent customer value across base")
        
        # Growth potential
        avg_predicted = clv_df['PredictedCLV_3Y'].mean()
        avg_historical = clv_df['HistoricalCLV'].mean()
        growth_potential = ((avg_predicted - avg_historical) / avg_historical) * 100
        
        if growth_potential > 50:
            insights.append(f"High growth potential: {growth_potential:.1f}% increase in CLV predicted")
        
        return insights
    
    def _analyze_customer_retention(self, df: pd.DataFrame, customer_col: str) -> Dict[str, Any]:
        """Advanced customer retention analysis with cohort analysis"""
        logger.info("🔄 Analyzing customer retention")
        
        # Prepare data for cohort analysis
        df['OrderDate'] = pd.to_datetime(df['OrderDate'])
        
        # Get customer's first purchase date
        customer_first = df.groupby(customer_col)['OrderDate'].min().reset_index()
        customer_first.columns = [customer_col, 'FirstPurchase']
        
        # Merge back to original data
        cohort_data = df.merge(customer_first, on=customer_col)
        
        # Calculate cohort periods
        cohort_data['CohortMonth'] = cohort_data['FirstPurchase'].dt.to_period('M')
        cohort_data['OrderMonth'] = cohort_data['OrderDate'].dt.to_period('M')
        cohort_data['CohortPeriod'] = (
            cohort_data['OrderMonth'] - cohort_data['CohortMonth']
        ).apply(lambda x: x.n + 1)
        
        # Create cohort table
        cohort_table = cohort_data.groupby(['CohortMonth', 'CohortPeriod']).agg({
            customer_col: 'nunique'
        }).reset_index()
        
        cohort_table.columns = ['CohortMonth', 'CohortPeriod', 'Customers']
        
        # Calculate cohort sizes
        cohort_sizes = cohort_table[cohort_table['CohortPeriod'] == 1][['CohortMonth', 'Customers']]
        cohort_sizes.columns = ['CohortMonth', 'CohortSize']
        
        # Merge cohort sizes
        cohort_table = cohort_table.merge(cohort_sizes, on='CohortMonth')
        cohort_table['RetentionRate'] = cohort_table['Customers'] / cohort_table['CohortSize']
        
        # Create pivot table for visualization
        retention_pivot = cohort_table.pivot(
            index='CohortMonth',
            columns='CohortPeriod',
            values='RetentionRate'
        ).fillna(0)
        
        # Calculate average retention rates by period
        avg_retention = cohort_table.groupby('CohortPeriod')['RetentionRate'].mean()
        
        # Calculate retention metrics
        initial_retention = avg_retention.get(2, 0)  # Period 2 retention
        steady_state_retention = avg_retention.tail(3).mean()  # Average of last 3 periods
        
        return {
            'cohort_table': cohort_table,
            'retention_pivot': retention_pivot,
            'avg_retention_by_period': avg_retention.to_dict(),
            'initial_retention_rate': initial_retention,
            'steady_state_retention_rate': steady_state_retention,
            'retention_insights': self._generate_retention_insights(avg_retention)
        }
    
    def _generate_retention_insights(self, avg_retention: pd.Series) -> List[str]:
        """Generate insights from retention analysis"""
        insights = []
        
        if len(avg_retention) >= 2:
            # Initial retention
            initial_retention = avg_retention.iloc[1] if len(avg_retention) > 1 else 0
            if initial_retention > 0.7:
                insights.append(f"Strong initial retention: {initial_retention:.1%} of customers make second purchase")
            elif initial_retention < 0.3:
                insights.append(f"Poor initial retention: Only {initial_retention:.1%} of customers make second purchase")
            
            # Retention trend
            if len(avg_retention) >= 6:
                recent_avg = avg_retention.tail(3).mean()
                early_avg = avg_retention.head(3).mean()
                
                if recent_avg > early_avg:
                    insights.append("Improving retention trend: Recent cohorts show better retention")
                elif recent_avg < early_avg:
                    insights.append("Declining retention trend: Recent cohorts show worse retention")
        
        return insights
    
    def _predict_customer_churn(self, df: pd.DataFrame, customer_col: str) -> Dict[str, Any]:
        """Predict customer churn using behavioral patterns"""
        logger.info("🔮 Predicting customer churn")
        
        # Calculate churn features
        current_date = df['OrderDate'].max()
        
        customer_features = df.groupby(customer_col).agg({
            'OrderDate': ['max', 'min', 'nunique'],
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean(),
            'OrderID': 'nunique'
        }).fillna(0)
        
        customer_features.columns = ['LastOrder', 'FirstOrder', 'ActiveMonths', 'TotalRevenue', 'DeliveryRate', 'TotalOrders']
        
        # Calculate churn indicators
        customer_features['DaysSinceLastOrder'] = (current_date - customer_features['LastOrder']).dt.days
        customer_features['OrderFrequency'] = customer_features['TotalOrders'] / customer_features['ActiveMonths']
        customer_features['AvgOrderValue'] = customer_features['TotalRevenue'] / customer_features['TotalOrders']
        customer_features['CustomerAge'] = (current_date - customer_features['FirstOrder']).dt.days
        
        # Simple churn scoring (0-100)
        def calculate_churn_score(row):
            score = 0
            
            # Recency factor (40% weight)
            if row['DaysSinceLastOrder'] > 180:
                score += 40
            elif row['DaysSinceLastOrder'] > 90:
                score += 25
            elif row['DaysSinceLastOrder'] > 30:
                score += 10
            
            # Frequency factor (30% weight)
            if row['OrderFrequency'] < 0.5:
                score += 30
            elif row['OrderFrequency'] < 1:
                score += 20
            elif row['OrderFrequency'] < 2:
                score += 10
            
            # Value factor (20% weight)
            if row['AvgOrderValue'] < 50:
                score += 20
            elif row['AvgOrderValue'] < 100:
                score += 10
            
            # Delivery factor (10% weight)
            if row['DeliveryRate'] < 0.8:
                score += 10
            
            return min(score, 100)
        
        customer_features['ChurnScore'] = customer_features.apply(calculate_churn_score, axis=1)
        customer_features['ChurnRisk'] = pd.cut(
            customer_features['ChurnScore'],
            bins=[0, 30, 60, 80, 100],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        # Churn risk distribution
        churn_distribution = customer_features['ChurnRisk'].value_counts().to_dict()
        
        # High-risk customers
        high_risk_customers = customer_features[customer_features['ChurnScore'] > 70]
        
        return {
            'churn_features': customer_features,
            'churn_distribution': churn_distribution,
            'high_risk_customers': high_risk_customers.to_dict('index'),
            'avg_churn_score': customer_features['ChurnScore'].mean(),
            'churn_insights': self._generate_churn_insights(customer_features)
        }
    
    def _generate_churn_insights(self, churn_df: pd.DataFrame) -> List[str]:
        """Generate insights from churn analysis"""
        insights = []
        
        avg_churn_score = churn_df['ChurnScore'].mean()
        
        if avg_churn_score > 60:
            insights.append(f"High overall churn risk: Average score {avg_churn_score:.1f}")
        elif avg_churn_score < 30:
            insights.append(f"Low overall churn risk: Average score {avg_churn_score:.1f}")
        
        # High-risk segment analysis
        high_risk_count = len(churn_df[churn_df['ChurnScore'] > 70])
        total_customers = len(churn_df)
        high_risk_percentage = (high_risk_count / total_customers) * 100
        
        if high_risk_percentage > 25:
            insights.append(f"High churn concentration: {high_risk_percentage:.1f}% of customers at high risk")
        
        # Common churn factors
        high_risk = churn_df[churn_df['ChurnScore'] > 70]
        if len(high_risk) > 0:
            avg_days_since_order = high_risk['DaysSinceLastOrder'].mean()
            if avg_days_since_order > 120:
                insights.append(f"Late orders are key churn indicator: High-risk customers haven't ordered in {avg_days_since_order:.0f} days")
        
        return insights
    
    def _generate_customer_insights(self, df: pd.DataFrame, customer_col: str) -> List[PredictiveInsight]:
        """Generate predictive customer insights"""
        insights = []
        
        # Insight 1: High-value customer identification
        customer_revenue = df.groupby(customer_col)['ExtendedPrice'].sum()
        top_threshold = customer_revenue.quantile(0.9)
        top_customers = customer_revenue[customer_revenue >= top_threshold]
        
        if len(top_customers) > 0:
            insights.append(PredictiveInsight(
                insight_type="high_value_customers",
                description=f"Identified {len(top_customers)} high-value customers (top 10%)",
                confidence_score=0.9,
                impact_level="high",
                recommended_action="Implement VIP program with exclusive benefits",
                supporting_data={
                    "count": len(top_customers),
                    "revenue_threshold": top_threshold,
                    "total_revenue": top_customers.sum()
                },
                business_value=top_customers.sum() * 0.1,  # 10% additional revenue potential
                implementation_effort="medium"
            ))
        
        # Insight 2: At-risk customer identification
        if 'OrderDate' in df.columns:
            current_date = df['OrderDate'].max()
            customer_last_order = df.groupby(customer_col)['OrderDate'].max()
            at_risk_customers = customer_last_order[
                (current_date - customer_last_order).dt.days > 90
            ]
            
            if len(at_risk_customers) > 0:
                insights.append(PredictiveInsight(
                    insight_type="at_risk_customers",
                    description=f"{len(at_risk_customers)} customers haven't ordered in 90+ days",
                    confidence_score=0.8,
                    impact_level="medium",
                    recommended_action="Launch re-engagement campaign with special offers",
                    supporting_data={
                        "count": len(at_risk_customers),
                        "days_threshold": 90
                    },
                    business_value=len(at_risk_customers) * 100,  # Estimated value per re-engaged customer
                    implementation_effort="low"
                ))
        
        return insights

# ============================================================================
# ADVANCED SALES PERFORMANCE ANALYTICS
# ============================================================================

class AdvancedSalesAnalytics:
    """Enterprise-grade sales performance analytics with benchmarking"""
    
    def __init__(self):
        self.performance_history = {}
    
    def analyze_sales_performance_comprehensive(self, fact_table: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive sales performance analysis"""
        logger.info("👔 Starting comprehensive sales performance analysis")
        
        employee_col = self._get_employee_column(fact_table)
        
        analysis_results = {
            'basic_metrics': self._calculate_basic_sales_metrics(fact_table, employee_col),
            'performance_ranking': self._calculate_performance_ranking(fact_table, employee_col),
            'efficiency_analysis': self._analyze_sales_efficiency(fact_table, employee_col),
            'trend_analysis': self._analyze_sales_trends(fact_table, employee_col),
            'benchmarking': self._benchmark_performance(fact_table, employee_col),
            'predictive_insights': self._generate_sales_insights(fact_table, employee_col)
        }
        
        logger.info("✅ Sales performance analysis completed")
        return analysis_results
    
    def _get_employee_column(self, df: pd.DataFrame) -> str:
        """Get employee column name with fallback"""
        return 'EmployeeName' if 'EmployeeName' in df.columns else 'EmployeeID'
    
    def _calculate_basic_sales_metrics(self, df: pd.DataFrame, employee_col: str) -> Dict[str, Any]:
        """Calculate comprehensive basic sales metrics"""
        sales_metrics = df.groupby(employee_col).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean(),
            'IsDelivered': 'sum',
            'OrderDate': ['min', 'max']
        }).round(2)
        
        sales_metrics.columns = ['Orders', 'Revenue', 'DeliveryRate', 'DeliveredOrders', 'FirstOrder', 'LastOrder']
        
        # Calculate additional metrics
        sales_metrics['AvgOrderValue'] = sales_metrics['Revenue'] / sales_metrics['Orders']
        sales_metrics['RevenuePerDay'] = sales_metrics['Revenue'] / ((sales_metrics['LastOrder'] - sales_metrics['FirstOrder']).dt.days + 1)
        sales_metrics['OrdersPerDay'] = sales_metrics['Orders'] / ((sales_metrics['LastOrder'] - sales_metrics['FirstOrder']).dt.days + 1)
        
        return {
            'total_employees': len(sales_metrics),
            'avg_revenue_per_employee': sales_metrics['Revenue'].mean(),
            'avg_orders_per_employee': sales_metrics['Orders'].mean(),
            'avg_delivery_rate': sales_metrics['DeliveryRate'].mean(),
            'avg_order_value': sales_metrics['AvgOrderValue'].mean(),
            'top_performer': sales_metrics['Revenue'].idxmax(),
            'bottom_performer': sales_metrics['Revenue'].idxmin(),
            'performance_spread': sales_metrics['Revenue'].max() - sales_metrics['Revenue'].min(),
            'revenue_concentration': (sales_metrics['Revenue'].max() / sales_metrics['Revenue'].sum()) * 100
        }
    
    def _calculate_performance_ranking(self, df: pd.DataFrame, employee_col: str) -> List[SalesPerformanceMetrics]:
        """Calculate detailed performance ranking with multiple metrics"""
        logger.info("🏆 Calculating performance ranking")
        
        # Calculate comprehensive metrics
        performance_data = df.groupby(employee_col).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean(),
            'CustomerID': 'nunique' if 'CustomerID' in df.columns else lambda x: 0,
            'OrderDate': ['min', 'max']
        }).round(2)
        
        performance_data.columns = ['Orders', 'Revenue', 'DeliveryRate', 'UniqueCustomers', 'FirstOrder', 'LastOrder']
        
        # Calculate derived metrics
        performance_data['AvgOrderValue'] = performance_data['Revenue'] / performance_data['Orders']
        performance_data['CustomersPerOrder'] = performance_data['UniqueCustomers'] / performance_data['Orders']
        performance_data['WorkDays'] = ((performance_data['LastOrder'] - performance_data['FirstOrder']).dt.days + 1)
        performance_data['RevenuePerDay'] = performance_data['Revenue'] / performance_data['WorkDays']
        performance_data['OrdersPerDay'] = performance_data['Orders'] / performance_data['WorkDays']
        
        # Calculate performance score (weighted combination)
        performance_data['RevenueScore'] = (performance_data['Revenue'] / performance_data['Revenue'].max()) * 40
        performance_data['DeliveryScore'] = performance_data['DeliveryRate'] * 30
        performance_data['EfficiencyScore'] = (performance_data['RevenuePerDay'] / performance_data['RevenuePerDay'].max()) * 20
        performance_data['CustomerScore'] = (performance_data['UniqueCustomers'] / performance_data['UniqueCustomers'].max()) * 10
        
        performance_data['PerformanceScore'] = (
            performance_data['RevenueScore'] + 
            performance_data['DeliveryScore'] + 
            performance_data['EfficiencyScore'] + 
            performance_data['CustomerScore']
        )
        
        # Create performance metrics objects
        performance_metrics = []
        performance_data_sorted = performance_data.sort_values('PerformanceScore', ascending=False)
        
        for rank, (employee, metrics) in enumerate(performance_data_sorted.iterrows(), 1):
            perf_metric = SalesPerformanceMetrics(
                employee_name=str(employee),
                total_revenue=metrics['Revenue'],
                total_orders=int(metrics['Orders']),
                avg_order_value=metrics['AvgOrderValue'],
                delivery_rate=metrics['DeliveryRate'],
                customer_satisfaction=metrics['CustomersPerOrder'],  # Proxy metric
                performance_score=metrics['PerformanceScore'],
                rank=rank,
                efficiency_ratio=metrics['RevenuePerDay'],
                growth_rate=0.0  # Would need historical data for this
            )
            performance_metrics.append(perf_metric)
        
        return performance_metrics
    
    def _analyze_sales_efficiency(self, df: pd.DataFrame, employee_col: str) -> Dict[str, Any]:
        """Analyze sales efficiency and productivity"""
        logger.info("⚡ Analyzing sales efficiency")
        
        # Calculate efficiency metrics
        efficiency_data = df.groupby(employee_col).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'OrderDate': ['min', 'max'],
            'CustomerID': 'nunique' if 'CustomerID' in df.columns else lambda x: 0
        })
        
        efficiency_data.columns = ['Orders', 'Revenue', 'FirstOrder', 'LastOrder', 'UniqueCustomers']
        
        # Calculate efficiency ratios
        efficiency_data['WorkDays'] = ((efficiency_data['LastOrder'] - efficiency_data['FirstOrder']).dt.days + 1)
        efficiency_data['RevenuePerOrder'] = efficiency_data['Revenue'] / efficiency_data['Orders']
        efficiency_data['RevenuePerDay'] = efficiency_data['Revenue'] / efficiency_data['WorkDays']
        efficiency_data['OrdersPerDay'] = efficiency_data['Orders'] / efficiency_data['WorkDays']
        efficiency_data['CustomersPerDay'] = efficiency_data['UniqueCustomers'] / efficiency_data['WorkDays']
        
        # Efficiency classification
        efficiency_data['EfficiencyTier'] = pd.cut(
            efficiency_data['RevenuePerDay'],
            bins=[0, 100, 500, 1000, float('inf')],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        return {
            'efficiency_table': efficiency_data,
            'avg_revenue_per_day': efficiency_data['RevenuePerDay'].mean(),
            'avg_orders_per_day': efficiency_data['OrdersPerDay'].mean(),
            'efficiency_distribution': efficiency_data['EfficiencyTier'].value_counts().to_dict(),
            'most_efficient': efficiency_data['RevenuePerDay'].idxmax(),
            'least_efficient': efficiency_data['RevenuePerDay'].idxmin(),
            'efficiency_insights': self._generate_efficiency_insights(efficiency_data)
        }
    
    def _generate_efficiency_insights(self, efficiency_df: pd.DataFrame) -> List[str]:
        """Generate insights from efficiency analysis"""
        insights = []
        
        # Efficiency variation
        efficiency_cv = (efficiency_df['RevenuePerDay'].std() / efficiency_df['RevenuePerDay'].mean()) * 100
        
        if efficiency_cv > 100:
            insights.append(f"High efficiency variation (CV: {efficiency_cv:.1f}%) indicates inconsistent performance")
        elif efficiency_cv < 50:
            insights.append(f"Consistent efficiency across team (CV: {efficiency_cv:.1f}%)")
        
        # Top performer dominance
        top_performer_revenue = efficiency_df['RevenuePerDay'].max()
        avg_revenue = efficiency_df['RevenuePerDay'].mean()
        dominance_ratio = (top_performer_revenue / avg_revenue)
        
        if dominance_ratio > 3:
            insights.append(f"Top performer dominates with {dominance_ratio:.1f}x average daily revenue")
        
        # Efficiency tiers
        high_efficiency_count = len(efficiency_df[efficiency_df['EfficiencyTier'] == 'Very High'])
        total_employees = len(efficiency_df)
        high_efficiency_percentage = (high_efficiency_count / total_employees) * 100
        
        if high_efficiency_percentage < 20:
            insights.append(f"Only {high_efficiency_percentage:.1f}% of employees are highly efficient - consider training")
        
        return insights
    
    def _analyze_sales_trends(self, df: pd.DataFrame, employee_col: str) -> Dict[str, Any]:
        """Analyze sales trends over time"""
        logger.info("📈 Analyzing sales trends")
        
        if 'OrderDate' not in df.columns or 'OrderYear' not in df.columns:
            return {"error": "Temporal data not available"}
        
        # Monthly trends by employee
        monthly_trends = df.groupby(['OrderYear', 'OrderMonth', employee_col]).agg({
            'ExtendedPrice': 'sum',
            'OrderID': 'nunique'
        }).reset_index()
        
        monthly_trends['Date'] = pd.to_datetime(
            monthly_trends['OrderYear'].astype(str) + '-' + 
            monthly_trends['OrderMonth'].astype(str) + '-01'
        )
        
        # Calculate growth rates
        employee_growth = {}
        for employee in monthly_trends[employee_col].unique():
            employee_data = monthly_trends[monthly_trends[employee_col] == employee].sort_values('Date')
            
            if len(employee_data) >= 2:
                first_month = employee_data.iloc[0]['ExtendedPrice']
                last_month = employee_data.iloc[-1]['ExtendedPrice']
                growth_rate = ((last_month - first_month) / first_month) * 100 if first_month > 0 else 0
                
                employee_growth[employee] = growth_rate
        
        return {
            'monthly_trends': monthly_trends,
            'employee_growth_rates': employee_growth,
            'avg_growth_rate': np.mean(list(employee_growth.values())) if employee_growth else 0,
            'trend_insights': self._generate_trend_insights(employee_growth)
        }
    
    def _generate_trend_insights(self, growth_rates: Dict[str, float]) -> List[str]:
        """Generate insights from trend analysis"""
        insights = []
        
        if not growth_rates:
            return insights
        
        avg_growth = np.mean(list(growth_rates.values()))
        
        if avg_growth > 20:
            insights.append(f"Strong positive growth trend: Average {avg_growth:.1f}% growth")
        elif avg_growth < -10:
            insights.append(f"Declining performance: Average {avg_growth:.1f}% growth")
        
        # Growth consistency
        growth_std = np.std(list(growth_rates.values()))  # أضف () هنا
        if growth_std > 30:
            insights.append("Inconsistent growth patterns across team")
        
        return insights
    
    def _benchmark_performance(self, df: pd.DataFrame, employee_col: str) -> Dict[str, Any]:
        """Benchmark employee performance against team averages"""
        logger.info("🎯 Benchmarking performance")
        
        # Calculate benchmarks
        team_stats = df.groupby(employee_col).agg({
            'ExtendedPrice': 'sum',
            'OrderID': 'nunique',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean()
        })
        
        benchmarks = {
            'revenue_avg': team_stats['ExtendedPrice'].mean(),
            'revenue_median': team_stats['ExtendedPrice'].median(),
            'revenue_75th': team_stats['ExtendedPrice'].quantile(0.75),
            'revenue_90th': team_stats['ExtendedPrice'].quantile(0.9),
            'orders_avg': team_stats['OrderID'].mean(),
            'delivery_avg': team_stats['DeliveryStatus'].mean()
        }
        
        # Classify performance
        performance_classification = {}
        for employee, metrics in team_stats.iterrows():
            if metrics['ExtendedPrice'] >= benchmarks['revenue_90th']:
                classification = 'Top Performer'
            elif metrics['ExtendedPrice'] >= benchmarks['revenue_75th']:
                classification = 'Above Average'
            elif metrics['ExtendedPrice'] >= benchmarks['revenue_avg']:
                classification = 'Average'
            else:
                classification = 'Below Average'
            
            performance_classification[employee] = classification
        
        return {
            'benchmarks': benchmarks,
            'performance_classification': performance_classification,
            'top_performers': [emp for emp, cls in performance_classification.items() if cls == 'Top Performer'],
            'below_average': [emp for emp, cls in performance_classification.items() if cls == 'Below Average']
        }
    
    def _generate_sales_insights(self, df: pd.DataFrame, employee_col: str) -> List[PredictiveInsight]:
        """Generate predictive sales insights"""
        insights = []
        
        # Insight 1: Performance improvement opportunities
        employee_performance = df.groupby(employee_col).agg({
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean()
        })
        
        # Low delivery rate identification
        low_delivery = employee_performance[employee_performance['DeliveryStatus'] < 0.8]
        
        if len(low_delivery) > 0:
            insights.append(PredictiveInsight(
                insight_type="delivery_improvement",
                description=f"{len(low_delivery)} employees have delivery rates below 80%",
                confidence_score=0.85,
                impact_level="medium",
                recommended_action="Provide additional training and support for order fulfillment",
                supporting_data={
                    "count": len(low_delivery),
                    "employees": low_delivery.index.tolist()
                },
                business_value=len(low_delivery) * 500,  # Estimated improvement value
                implementation_effort="medium"
            ))
        
        # Insight 2: Revenue optimization
        revenue_std = employee_performance['ExtendedPrice'].std()
        revenue_mean = employee_performance['ExtendedPrice'].mean()
        
        if revenue_std > revenue_mean:
            insights.append(PredictiveInsight(
                insight_type="revenue_optimization",
                description="High revenue variation suggests optimization opportunities",
                confidence_score=0.75,
                impact_level="high",
                recommended_action="Implement best practices sharing and mentoring program",
                supporting_data={
                    "revenue_std": revenue_std,
                    "revenue_mean": revenue_mean,
                    "variation_ratio": revenue_std / revenue_mean
                },
                business_value=revenue_std * 0.2,  # 20% of variation potential
                implementation_effort="low"
            ))
        
        return insights

# ============================================================================
# ADVANCED TIME SERIES ANALYTICS
# ============================================================================

class AdvancedTimeSeriesAnalytics:
    """Advanced time series analysis with forecasting and seasonality detection"""
    
    def __init__(self):
        self.forecast_models = {}
    
    def analyze_time_series_comprehensive(self, fact_table: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive time series analysis"""
        logger.info("📈 Starting comprehensive time series analysis")
        
        analysis_results = {
            'monthly_trends': self._analyze_monthly_trends(fact_table),
            'seasonal_patterns': self._detect_seasonal_patterns(fact_table),
            'forecasting': self._generate_forecasts(fact_table),
            'anomaly_detection': self._detect_anomalies(fact_table),
            'time_insights': self._generate_time_insights(fact_table)
        }
        
        logger.info("✅ Time series analysis completed")
        return analysis_results
    
    def _analyze_monthly_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze monthly trends with statistical significance"""
        logger.info("📅 Analyzing monthly trends")
        
        if 'OrderYear' not in df.columns or 'OrderMonth' not in df.columns:
            return {"error": "Temporal columns not available"}
        
        # Prepare monthly data
        monthly_data = df.groupby(['OrderYear', 'OrderMonth']).agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').sum(),
            'IsDelivered': 'sum'
        }).reset_index()
        
        monthly_data['Date'] = pd.to_datetime(
            monthly_data['OrderYear'].astype(str) + '-' + 
            monthly_data['OrderMonth'].astype(str) + '-01'
        )
        
        monthly_data['DeliveryRate'] = monthly_data['IsDelivered'] / monthly_data['OrderID']
        
        # Calculate trend for each metric
        trends = {}
        
        for metric in ['OrderID', 'ExtendedPrice', 'DeliveryRate']:
            if metric in monthly_data.columns:
                x = np.arange(len(monthly_data))
                y = monthly_data[metric].values
                
                # Linear regression
                slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
                
                # Determine trend direction
                if p_value < 0.05:  # Statistically significant
                    if slope > 0:
                        trend_direction = 'increasing'
                    else:
                        trend_direction = 'decreasing'
                    trend_strength = abs(r_value)
                else:
                    trend_direction = 'stable'
                    trend_strength = 0
                
                trends[metric] = TrendAnalysis(
                    metric_name=metric,
                    trend_direction=trend_direction,
                    trend_strength=trend_strength,
                    seasonal_pattern=False,  # Will be determined separately
                    forecast_values=[],
                    confidence_interval=(0, 0),
                    seasonality_strength=0,
                    forecast_accuracy=0
                )
        
        return {
            'monthly_data': monthly_data,
            'trends': trends,
            'total_months': len(monthly_data),
            'date_range': {
                'start': monthly_data['Date'].min(),
                'end': monthly_data['Date'].max()
            }
        }
    
    def _detect_seasonal_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect seasonal patterns in the data"""
        logger.info("🔄 Detecting seasonal patterns")
        
        if 'OrderMonth' not in df.columns:
            return {"error": "Month column not available"}
        
        # Monthly aggregation
        monthly_patterns = df.groupby('OrderMonth').agg({
            'OrderID': 'nunique',
            'ExtendedPrice': 'sum',
            'DeliveryStatus': lambda x: (x == 'Livrée').mean()
        }).reset_index()
        
        # Calculate seasonal indices
        for metric in ['OrderID', 'ExtendedPrice']:
            if metric in monthly_patterns.columns:
                avg_monthly = monthly_patterns[metric].mean()
                monthly_patterns[f'{metric}_SeasonalIndex'] = monthly_patterns[metric] / avg_monthly
        
        # Identify peak and low seasons
        peak_month = monthly_patterns.loc[monthly_patterns['ExtendedPrice'].idxmax(), 'OrderMonth']
        low_month = monthly_patterns.loc[monthly_patterns['ExtendedPrice'].idxmin(), 'OrderMonth']
        
        # Calculate seasonality strength
        seasonal_strength = (monthly_patterns['ExtendedPrice'].max() - monthly_patterns['ExtendedPrice'].min()) / monthly_patterns['ExtendedPrice'].mean()
        
        return {
            'monthly_patterns': monthly_patterns,
            'peak_month': peak_month,
            'low_month': low_month,
            'seasonality_strength': seasonal_strength,
            'has_seasonality': seasonal_strength > 0.3
        }
    
    def _generate_forecasts(self, df: pd.DataFrame, periods: int = 6) -> Dict[str, Any]:
        """Generate forecasts using multiple methods"""
        logger.info(f"🔮 Generating {periods}-month forecasts")
        
        if 'OrderYear' not in df.columns or 'OrderMonth' not in df.columns:
            return {"error": "Temporal columns not available"}
        
        # Prepare time series data
        monthly_data = df.groupby(['OrderYear', 'OrderMonth']).agg({
            'ExtendedPrice': 'sum',
            'OrderID': 'nunique'
        }).reset_index()
        
        monthly_data['Date'] = pd.to_datetime(
            monthly_data['OrderYear'].astype(str) + '-' + 
            monthly_data['OrderMonth'].astype(str) + '-01'
        )
        
        forecasts = {}
        
        for metric in ['ExtendedPrice', 'OrderID']:
            if metric in monthly_data.columns:
                # Simple linear regression forecast
                x = np.arange(len(monthly_data))
                y = monthly_data[metric].values
                
                model = LinearRegression()
                model.fit(x.reshape(-1, 1), y)
                
                # Generate forecast
                future_x = np.arange(len(monthly_data), len(monthly_data) + periods)
                forecast_values = model.predict(future_x.reshape(-1, 1))
                
                # Calculate confidence intervals (simplified)
                residuals = y - model.predict(x.reshape(-1, 1))
                std_error = np.std(residuals)
                confidence_interval = (
                    forecast_values - 1.96 * std_error,
                    forecast_values + 1.96 * std_error
                )
                
                forecasts[metric] = {
                    'values': forecast_values.tolist(),
                    'confidence_interval': (confidence_interval[0].tolist(), confidence_interval[1].tolist()),
                    'method': 'linear_regression',
                    'accuracy': 0.75  # Placeholder
                }
        
        return {
            'forecasts': forecasts,
            'periods': periods,
            'last_historical_date': monthly_data['Date'].max()
        }
    
    def _detect_anomalies(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect anomalies in the time series data"""
        logger.info("🚨 Detecting anomalies")
        
        if 'OrderYear' not in df.columns or 'OrderMonth' not in df.columns:
            return {"error": "Temporal columns not available"}
        
        # Monthly aggregation
        monthly_data = df.groupby(['OrderYear', 'OrderMonth']).agg({
            'ExtendedPrice': 'sum',
            'OrderID': 'nunique'
        }).reset_index()
        
        anomalies = {}
        
        for metric in ['ExtendedPrice', 'OrderID']:
            if metric in monthly_data.columns:
                # Z-score based anomaly detection
                values = monthly_data[metric].values
                z_scores = np.abs(stats.zscore(values))
                
                # Identify anomalies (z-score > 2)
                anomaly_indices = np.where(z_scores > 2)[0]
                
                if len(anomaly_indices) > 0:
                    anomaly_data = monthly_data.iloc[anomaly_indices].copy()
                    anomaly_data['Z_Score'] = z_scores[anomaly_indices]
                    
                    anomalies[metric] = {
                        'count': len(anomaly_indices),
                        'data': anomaly_data.to_dict('records'),
                        'threshold': 2
                    }
        
        return {
            'anomalies': anomalies,
            'total_anomalies': sum(len(a.get('data', [])) for a in anomalies.values()),
            'anomaly_rate': sum(len(a.get('data', [])) for a in anomalies.values()) / len(monthly_data)
        }
    
    def _generate_time_insights(self, df: pd.DataFrame) -> List[PredictiveInsight]:
        """Generate time-based predictive insights"""
        insights = []
        
        # Insight 1: Seasonal opportunity
        if 'OrderMonth' in df.columns:
            monthly_revenue = df.groupby('OrderMonth')['ExtendedPrice'].sum()
            peak_month = monthly_revenue.idxmax()
            peak_revenue = monthly_revenue.max()
            avg_revenue = monthly_revenue.mean()
            
            if peak_revenue > avg_revenue * 1.5:
                insights.append(PredictiveInsight(
                    insight_type="seasonal_opportunity",
                    description=f"Month {peak_month} shows strong seasonal pattern ({peak_revenue/avg_revenue:.1f}x average)",
                    confidence_score=0.8,
                    impact_level="high",
                    recommended_action=f"Plan marketing campaigns for month {peak_month}",
                    supporting_data={
                        "peak_month": peak_month,
                        "peak_revenue": peak_revenue,
                        "avg_revenue": avg_revenue,
                        "seasonal_multiplier": peak_revenue / avg_revenue
                    },
                    business_value=peak_revenue * 0.1,  # 10% improvement potential
                    implementation_effort="low"
                ))
        
        # Insight 2: Growth trend
        if 'OrderYear' in df.columns:
            yearly_revenue = df.groupby('OrderYear')['ExtendedPrice'].sum()
            if len(yearly_revenue) >= 2:
                recent_growth = (yearly_revenue.iloc[-1] - yearly_revenue.iloc[-2]) / yearly_revenue.iloc[-2]
                
                if recent_growth > 0.2:
                    insights.append(PredictiveInsight(
                        insight_type="positive_growth",
                        description=f"Strong growth trend detected: {recent_growth*100:.1f}% year-over-year",
                        confidence_score=0.9,
                        impact_level="high",
                        recommended_action="Invest in scaling operations to support growth",
                        supporting_data={
                            "growth_rate": recent_growth,
                            "recent_year": yearly_revenue.index[-1],
                            "previous_year": yearly_revenue.index[-2]
                        },
                        business_value=yearly_revenue.iloc[-1] * recent_growth * 0.5,
                        implementation_effort="medium"
                    ))
        
        return insights

# ============================================================================
# LEGACY COMPATIBILITY FUNCTIONS
# ============================================================================

def calculate_kpi_metrics(fact_table: pd.DataFrame) -> Dict:
    """Legacy function for backward compatibility"""
    logger.info("📊 Calculating KPI metrics (legacy mode)")
    
    kpis = {}
    
    # Basic KPIs
    kpis['total_orders'] = fact_table['OrderID'].nunique()
    kpis['orders_delivered'] = fact_table[fact_table['DeliveryStatus'] == 'Livrée']['OrderID'].nunique()
    kpis['orders_not_delivered'] = fact_table[fact_table['DeliveryStatus'] == 'Non Livrée']['OrderID'].nunique()
    kpis['delivery_rate'] = (kpis['orders_delivered'] / kpis['total_orders'] * 100) if kpis['total_orders'] > 0 else 0
    kpis['total_revenue'] = fact_table['ExtendedPrice'].sum()
    kpis['delivered_revenue'] = fact_table[fact_table['DeliveryStatus'] == 'Livrée']['ExtendedPrice'].sum()
    kpis['pending_revenue'] = fact_table[fact_table['DeliveryStatus'] == 'Non Livrée']['ExtendedPrice'].sum()
    kpis['average_order_value'] = kpis['total_revenue'] / kpis['total_orders'] if kpis['total_orders'] > 0 else 0
    
    # Customer KPIs
    customer_col = 'CustomerName' if 'CustomerName' in fact_table.columns else 'CustomerID'
    kpis['unique_customers'] = fact_table[customer_col].nunique()
    
    # Employee KPIs
    employee_col = 'EmployeeName' if 'EmployeeName' in fact_table.columns else 'EmployeeID'
    kpis['unique_employees'] = fact_table[employee_col].nunique()
    
    return kpis

def analyze_by_customer(fact_table: pd.DataFrame) -> pd.DataFrame:
    """Legacy function for backward compatibility"""
    logger.info("👥 Analyzing by customer (legacy mode)")
    
    customer_col = 'CustomerName' if 'CustomerName' in fact_table.columns else 'CustomerID'
    
    analysis = fact_table.groupby([customer_col, 'DeliveryStatus']).agg({
        'OrderID': 'nunique',
        'ExtendedPrice': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    analysis.columns = ['Client', 'StatutLivraison', 'NombreCommandes', 'ChiffreAffaires', 'QuantiteTotale']
    
    # Calculate percentage
    total_by_customer = analysis.groupby('Client')['NombreCommandes'].sum().reset_index()
    total_by_customer.columns = ['Client', 'TotalCommandes']
    
    analysis = analysis.merge(total_by_customer, on='Client')
    analysis['Pourcentage'] = (analysis['NombreCommandes'] / analysis['TotalCommandes'] * 100).round(2)
    
    return analysis.sort_values('ChiffreAffaires', ascending=False)

def analyze_by_employee(fact_table: pd.DataFrame) -> pd.DataFrame:
    """Legacy function for backward compatibility"""
    logger.info("👔 Analyzing by employee (legacy mode)")
    
    employee_col = 'EmployeeName' if 'EmployeeName' in fact_table.columns else 'EmployeeID'
    
    analysis = fact_table.groupby([employee_col, 'DeliveryStatus']).agg({
        'OrderID': 'nunique',
        'ExtendedPrice': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    analysis.columns = ['Employe', 'StatutLivraison', 'NombreCommandes', 'ChiffreAffaires', 'QuantiteTotale']
    
    # Calculate percentage
    total_by_employee = analysis.groupby('Employe')['NombreCommandes'].sum().reset_index()
    total_by_employee.columns = ['Employe', 'TotalCommandes']
    
    analysis = analysis.merge(total_by_employee, on='Employe')
    analysis['Pourcentage'] = (analysis['NombreCommandes'] / analysis['TotalCommandes'] * 100).round(2)
    
    return analysis.sort_values(['Employe', 'StatutLivraison'])

def analyze_by_time(fact_table: pd.DataFrame) -> pd.DataFrame:
    """Legacy function for backward compatibility"""
    logger.info("📅 Analyzing by time (legacy mode)")
    
    if 'OrderYear' not in fact_table.columns or 'OrderMonth' not in fact_table.columns:
        logger.warning("⚠️ Temporal columns missing")
        return pd.DataFrame()
    
    analysis = fact_table.groupby(['OrderYear', 'OrderMonth', 'DeliveryStatus']).agg({
        'OrderID': 'nunique',
        'ExtendedPrice': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    analysis.columns = ['Year', 'Month', 'Status', 'NombreCommandes', 'ChiffreAffaires', 'QuantiteTotale']
    
    return analysis.sort_values(['Year', 'Month'])

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Load data
    integration_dir = Path(__file__).parent.parent / 'data' / 'Global_Northwind'
    fact_path = integration_dir / 'fact_orders.parquet'
    
    if fact_path.exists():
        logger.info(f"📥 Loading data: {fact_path}")
        fact_table = pd.read_parquet(fact_path)
        
        # Test advanced analytics
        customer_analytics = AdvancedCustomerAnalytics()
        sales_analytics = AdvancedSalesAnalytics()
        time_analytics = AdvancedTimeSeriesAnalytics()
        
        # Run comprehensive analyses
        customer_results = customer_analytics.analyze_customers_comprehensive(fact_table)
        sales_results = sales_analytics.analyze_sales_performance_comprehensive(fact_table)
        time_results = time_analytics.analyze_time_series_comprehensive(fact_table)
        
        logger.info("✅ Advanced analytics completed successfully!")
    else:
        logger.error(f"❌ Data file not found: {fact_path}")
        logger.info("💡 Please run etl.py first to generate data")