"""
Advanced Data Visualization Module - Enterprise Edition
========================================================
Professional Visualization Suite with Interactive Charts

Author: ING3 Sécu - Business Intelligence
Date: 2025
Version: 2.0 Enterprise
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union, Any
import logging
import json
import time
from datetime import datetime, timedelta
import warnings

# Visualization Libraries
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Suppress warnings
warnings.filterwarnings('ignore')

# Initialize logger
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

class VisualizationConfig:
    """Configuration for visualizations"""
    
    COLOR_PALETTES = {
        'dark': {
            'primary': '#1f77b4',
            'success': '#2ca02c',
            'warning': '#ff7f0e',
            'danger': '#d62728',
            'info': '#17becf',
            'secondary': '#9467bd',
            'background': '#1e1e1e',
            'text': '#ffffff',
            'grid': '#404040'
        },
        'light': {
            'primary': '#1f77b4',
            'success': '#2ca02c',
            'warning': '#ff7f0e',
            'danger': '#d62728',
            'info': '#17becf',
            'secondary': '#9467bd',
            'background': '#ffffff',
            'text': '#000000',
            'grid': '#e0e0e0'
        }
    }
    
    CHART_CONFIGS = {
        'default_height': 500,
        'default_width': 1200,
        'animation_duration': 1000
    }

# ============================================================================
# BASE VISUALIZATION ENGINE
# ============================================================================

class VisualizationEngine:
    """Base visualization engine"""
    
    def __init__(self, theme: str = 'dark'):
        self.theme = theme
        self.colors = VisualizationConfig.COLOR_PALETTES.get(
            theme, VisualizationConfig.COLOR_PALETTES['dark']
        )
        self.config = VisualizationConfig()
        self.performance_metrics = {}
        self._setup_matplotlib()
        
        logger.info(f"🎨 Visualization Engine initialized with theme: {theme}")
    
    def _setup_matplotlib(self):
        """Setup matplotlib styling"""
        if self.theme == 'dark':
            plt.style.use('dark_background')
            sns.set_palette("husl")
        else:
            plt.style.use('seaborn-v0_8-whitegrid')
            sns.set_palette("Set2")
        
        plt.rcParams.update({
            'figure.figsize': (12, 8),
            'font.size': 12,
            'axes.titlesize': 14,
            'axes.labelsize': 12
        })
    
    def create_figure_layout(self, title: str, height: int = None, 
                           width: int = None, show_legend: bool = True) -> dict:
        """Create consistent figure layout"""
        layout = {
            'title': {
                'text': title,
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18, 'color': self.colors['text']}
            },
            'paper_bgcolor': self.colors['background'],
            'plot_bgcolor': self.colors['background'],
            'font': {'color': self.colors['text'], 'family': 'Arial'},
            'height': height or self.config.CHART_CONFIGS['default_height'],
            'width': width or self.config.CHART_CONFIGS['default_width'],
            'margin': dict(t=80, b=80, l=80, r=80),
            'xaxis': {
                'gridcolor': self.colors['grid'],
                'linecolor': self.colors['grid'],
                'tickfont': {'color': self.colors['text']}
            },
            'yaxis': {
                'gridcolor': self.colors['grid'],
                'linecolor': self.colors['grid'],
                'tickfont': {'color': self.colors['text']}
            }
        }
        
        if show_legend:
            layout['legend'] = {
                'bgcolor': self.colors['background'],
                'bordercolor': self.colors['grid'],
                'font': {'color': self.colors['text']}
            }
        
        if self.theme == 'dark':
            layout['template'] = 'plotly_dark'
        
        return layout
    
    def _save_figure(self, fig: go.Figure, output_path: Path, filename: str):
        """Save figure in multiple formats"""
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save as HTML
            html_path = output_path.with_suffix('.html')
            fig.write_html(str(html_path))
            
            logger.info(f"💾 Saved {filename} to {html_path}")
            
        except Exception as e:
            logger.error(f"❌ Error saving {filename}: {str(e)}")

# ============================================================================
# KPI VISUALIZATIONS
# ============================================================================

class KPIVisualizer(VisualizationEngine):
    """KPI visualizations"""
    
    def create_kpi_dashboard(self, kpis: Dict[str, Any], 
                           output_path: Optional[Path] = None) -> go.Figure:
        """Create KPI dashboard"""
        logger.info("📊 Creating KPI dashboard")
        
        fig = make_subplots(
            rows=2, cols=3,
            specs=[[{"type": "indicator"}] * 3] * 2,
            subplot_titles=[
                "Total Orders", "Delivered", "Pending",
                "Delivery Rate", "Total Revenue", "Avg Order Value"
            ],
            vertical_spacing=0.15,
            horizontal_spacing=0.1
        )
        
        # Total Orders
        fig.add_trace(go.Indicator(
            mode="number",
            value=kpis.get('total_orders', 0),
            title={'text': 'Total Orders'},
            number={'font': {'size': 40, 'color': self.colors['primary']}}
        ), row=1, col=1)
        
        # Delivered
        fig.add_trace(go.Indicator(
            mode="number",
            value=kpis.get('orders_delivered', 0),
            title={'text': 'Delivered'},
            number={'font': {'size': 40, 'color': self.colors['success']}}
        ), row=1, col=2)
        
        # Pending
        fig.add_trace(go.Indicator(
            mode="number",
            value=kpis.get('orders_not_delivered', 0),
            title={'text': 'Pending'},
            number={'font': {'size': 40, 'color': self.colors['warning']}}
        ), row=1, col=3)
        
        # Delivery Rate
        fig.add_trace(go.Indicator(
            mode="gauge+number",
            value=kpis.get('delivery_rate', 0),
            title={'text': 'Delivery Rate (%)'},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': self.colors['success']},
                'steps': [
                    {'range': [0, 70], 'color': self.colors['danger']},
                    {'range': [70, 90], 'color': self.colors['warning']}
                ]
            }
        ), row=2, col=1)
        
        # Revenue
        fig.add_trace(go.Indicator(
            mode="number",
            value=kpis.get('total_revenue', 0),
            title={'text': 'Total Revenue ($)'},
            number={'font': {'size': 35, 'color': self.colors['secondary']}, 'prefix': '$'}
        ), row=2, col=2)
        
        # Avg Order Value
        fig.add_trace(go.Indicator(
            mode="number",
            value=kpis.get('average_order_value', 0),
            title={'text': 'Avg Order ($)'},
            number={'font': {'size': 35, 'color': self.colors['info']}, 'prefix': '$'}
        ), row=2, col=3)
        
        fig.update_layout(
            title_text="📊 Executive KPI Dashboard",
            height=700,
            **self.create_figure_layout("", show_legend=False)
        )
        
        if output_path:
            self._save_figure(fig, output_path, 'kpi_dashboard')
        
        return fig
    
    def create_enhanced_delivery_pie(self, fact_table: pd.DataFrame,
                                    output_path: Optional[Path] = None) -> go.Figure:
        """Create delivery status pie chart"""
        logger.info("📊 Creating delivery status pie chart")
        
        status_counts = fact_table['DeliveryStatus'].value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            hole=0.6,
            marker=dict(
                colors=[self.colors['success'], self.colors['warning']],
                line=dict(color=self.colors['background'], width=2)
            ),
            textinfo='label+percent',
            textfont=dict(size=14, color=self.colors['text'])
        )])
        
        total = status_counts.sum()
        fig.add_annotation(
            text=f'<b>{total:,}</b><br>Total Orders',
            x=0.5, y=0.5,
            font=dict(size=16, color=self.colors['text']),
            showarrow=False
        )
        
        fig.update_layout(
            title="Delivery Status Distribution",
            **self.create_figure_layout("")
        )
        
        if output_path:
            self._save_figure(fig, output_path, 'delivery_status')
        
        return fig
    
    def create_trend_analysis(self, data: pd.DataFrame, 
                            date_col: str, value_cols: List[str],
                            title: str = "Trend Analysis",
                            output_path: Optional[Path] = None) -> go.Figure:
        """Create trend analysis"""
        logger.info(f"📈 Creating trend analysis")
        
        fig = go.Figure()
        
        colors = [
            self.colors['primary'], self.colors['success'], 
            self.colors['warning'], self.colors['danger']
        ]
        
        for i, col in enumerate(value_cols):
            if col not in data.columns:
                continue
            
            color = colors[i % len(colors)]
            
            fig.add_trace(go.Scatter(
                x=data[date_col],
                y=data[col],
                name=col,
                line=dict(color=color, width=3),
                mode='lines+markers'
            ))
        
        fig.update_layout(
            title=title,
            **self.create_figure_layout(title)
        )
        
        if output_path:
            self._save_figure(fig, output_path, 'trend_analysis')
        
        return fig

# ============================================================================
# CUSTOMER ANALYTICS
# ============================================================================

class CustomerAnalyticsVisualizer(VisualizationEngine):
    """Customer analytics visualizations"""
    
    def create_customer_segmentation(self, data: pd.DataFrame,
                                   customer_col: str = 'CustomerName',
                                   revenue_col: str = 'ExtendedPrice',
                                   orders_col: str = 'OrderID',
                                   output_path: Optional[Path] = None) -> go.Figure:
        """Create customer segmentation"""
        logger.info("👥 Creating customer segmentation")
        
        customer_metrics = data.groupby(customer_col).agg({
            revenue_col: 'sum',
            orders_col: 'nunique'
        }).reset_index()
        
        customer_metrics.columns = ['Customer', 'Revenue', 'Orders']
        
        customer_metrics['Segment'] = pd.cut(
            customer_metrics['Orders'],
            bins=[0, 1, 3, 5, float('inf')],
            labels=['One-Time', 'Regular', 'VIP', 'Premium']
        )
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Revenue Distribution', 'Order Distribution', 
                          'Segment Breakdown', 'Customer Value Matrix'),
            specs=[[{"type": "histogram"}, {"type": "histogram"}],
                   [{"type": "pie"}, {"type": "scatter"}]]
        )
        
        # Revenue distribution
        fig.add_trace(
            go.Histogram(
                x=customer_metrics['Revenue'],
                name='Revenue',
                marker_color=self.colors['primary']
            ),
            row=1, col=1
        )
        
        # Order distribution
        fig.add_trace(
            go.Histogram(
                x=customer_metrics['Orders'],
                name='Orders',
                marker_color=self.colors['success']
            ),
            row=1, col=2
        )
        
        # Segment breakdown
        segment_counts = customer_metrics['Segment'].value_counts()
        fig.add_trace(
            go.Pie(
                labels=segment_counts.index,
                values=segment_counts.values,
                hole=0.4
            ),
            row=2, col=1
        )
        
        # Customer value matrix
        fig.add_trace(
            go.Scatter(
                x=customer_metrics['Orders'],
                y=customer_metrics['Revenue'],
                mode='markers',
                marker=dict(size=8, color=self.colors['info'])
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text="👥 Customer Analytics Dashboard",
            height=800,
            **self.create_figure_layout("", show_legend=False)
        )
        
        if output_path:
            self._save_figure(fig, output_path, 'customer_segmentation')
        
        return fig

# ============================================================================
# SALES PERFORMANCE
# ============================================================================

class SalesPerformanceVisualizer(VisualizationEngine):
    """Sales performance visualizations"""
    
    def create_sales_leaderboard(self, data: pd.DataFrame,
                               employee_col: str = 'EmployeeName',
                               revenue_col: str = 'ExtendedPrice',
                               orders_col: str = 'OrderID',
                               delivery_col: str = 'IsDelivered',
                               output_path: Optional[Path] = None) -> go.Figure:
        """Create sales leaderboard"""
        logger.info("🏆 Creating sales leaderboard")
        
        sales_metrics = data.groupby(employee_col).agg({
            revenue_col: 'sum',
            orders_col: 'nunique',
            delivery_col: 'mean'
        }).reset_index()
        
        sales_metrics.columns = ['Employee', 'Revenue', 'Orders', 'DeliveryRate']
        sales_metrics['DeliveryRate'] = sales_metrics['DeliveryRate'] * 100
        sales_metrics = sales_metrics.sort_values('Revenue', ascending=False)
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Revenue Leaderboard', 'Orders Leaderboard',
                          'Delivery Performance', 'Performance Matrix'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # Revenue
        fig.add_trace(
            go.Bar(
                x=sales_metrics['Employee'],
                y=sales_metrics['Revenue'],
                marker_color=self.colors['primary']
            ),
            row=1, col=1
        )
        
        # Orders
        fig.add_trace(
            go.Bar(
                x=sales_metrics['Employee'],
                y=sales_metrics['Orders'],
                marker_color=self.colors['success']
            ),
            row=1, col=2
        )
        
        # Delivery Rate
        fig.add_trace(
            go.Bar(
                x=sales_metrics['Employee'],
                y=sales_metrics['DeliveryRate'],
                marker_color=self.colors['warning']
            ),
            row=2, col=1
        )
        
        # Scatter
        fig.add_trace(
            go.Scatter(
                x=sales_metrics['Orders'],
                y=sales_metrics['Revenue'],
                mode='markers',
                marker=dict(size=10, color=self.colors['secondary'])
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text="🏆 Sales Performance Dashboard",
            height=800,
            **self.create_figure_layout("")
        )
        
        if output_path:
            self._save_figure(fig, output_path, 'sales_leaderboard')
        
        return fig

# ============================================================================
# MAIN FUNCTIONS
# ============================================================================

def create_delivery_status_pie(fact_table: pd.DataFrame, 
                             output_path: Optional[Path] = None,
                             theme: str = 'dark') -> go.Figure:
    """Create delivery status pie chart"""
    visualizer = KPIVisualizer(theme)
    return visualizer.create_enhanced_delivery_pie(fact_table, output_path)

def create_monthly_trend(fact_table: pd.DataFrame,
                        output_path: Optional[Path] = None,
                        theme: str = 'dark') -> go.Figure:
    """Create monthly trend analysis"""
    visualizer = KPIVisualizer(theme)
    
    if 'OrderYear' not in fact_table.columns or 'OrderMonth' not in fact_table.columns:
        logger.warning("⚠️ Temporal columns not found")
        return None
    
    monthly_data = fact_table.groupby(['OrderYear', 'OrderMonth']).agg({
        'OrderID': 'nunique',
        'ExtendedPrice': 'sum'
    }).reset_index()
    
    monthly_data['Date'] = pd.to_datetime(
        monthly_data['OrderYear'].astype(str) + '-' + 
        monthly_data['OrderMonth'].astype(str) + '-01'
    )
    
    return visualizer.create_trend_analysis(
        monthly_data,
        'Date',
        ['OrderID', 'ExtendedPrice'],
        "Monthly Performance Trends",
        output_path
    )

def create_customer_analysis(fact_table: pd.DataFrame,
                           output_path: Optional[Path] = None,
                           theme: str = 'dark') -> go.Figure:
    """Create customer analysis"""
    visualizer = CustomerAnalyticsVisualizer(theme)
    return visualizer.create_customer_segmentation(fact_table, output_path=output_path)

def create_sales_performance(fact_table: pd.DataFrame,
                           output_path: Optional[Path] = None,
                           theme: str = 'dark') -> go.Figure:
    """Create sales performance dashboard"""
    visualizer = SalesPerformanceVisualizer(theme)
    return visualizer.create_sales_leaderboard(fact_table, output_path=output_path)

def generate_all_visualizations(fact_table: pd.DataFrame, 
                              kpis: Dict[str, Any],
                              output_dir: Path,
                              theme: str = 'dark') -> None:
    """Generate all visualizations"""
    logger.info("=" * 80)
    logger.info("📊 GENERATING ALL VISUALIZATIONS")
    logger.info("=" * 80)
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # KPI Dashboard
    kpi_viz = KPIVisualizer(theme)
    kpi_viz.create_kpi_dashboard(kpis, output_dir / 'kpi_dashboard.html')
    
    # Delivery Status
    create_delivery_status_pie(fact_table, output_dir / 'delivery_status.html', theme)
    
    # Monthly Trend
    create_monthly_trend(fact_table, output_dir / 'monthly_trend.html', theme)
    
    # Customer Analysis
    create_customer_analysis(fact_table, output_dir / 'customer_analysis.html', theme)
    
    # Sales Performance
    create_sales_performance(fact_table, output_dir / 'sales_performance.html', theme)
    
    logger.info("✅ All visualizations generated!")
    logger.info(f"📁 Output: {output_dir}")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)-8s | %(message)s'
    )
    
    integration_dir = Path(__file__).parent.parent / 'data' / 'integration'
    fact_path = integration_dir / 'fact_orders.parquet'
    
    if fact_path.exists():
        logger.info(f"📥 Loading: {fact_path}")
        fact_table = pd.read_parquet(fact_path)
        
        from transformations import calculate_kpi_metrics
        kpis = calculate_kpi_metrics(fact_table)
        
        figures_dir = Path(__file__).parent.parent / 'figures'
        generate_all_visualizations(fact_table, kpis, figures_dir, theme='dark')
        
        logger.info("✅ Done!")
    else:
        logger.error(f"❌ File not found: {fact_path}")