# -*- coding: utf-8 -*-
"""Global Well Being Project - Enhanced Dashboard

Upgraded with advanced filtering, multi-country selection, summary cards, and enhanced AI insights.
"""

import dash
import pandas as pd
import numpy as np
import random
from dash import dcc, html, Input, Output, State, callback_context
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Load and prepare data
try:
    df = pd.read_csv("OECD-wellbeing.csv")
    print("✅ Data loaded successfully")
except FileNotFoundError:
    print("❌ Error: OECD-wellbeing.csv not found")
    print("Please make sure the CSV file is in the same directory as app.py")
    exit(1)
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit(1)

# Get unique values for dropdowns
unique_ages = df["Age"].unique()
unique_sexes = df["Sex"].unique()
unique_educations = df["Education"].unique()
unique_countries = sorted(df["Country"].unique())

df.info()

# LLM-like Narrative Generation Function
def generate_insight_narrative(measure, top_country, worst_country, global_avg, trend_direction, trend_pct, countries_count):
    """Generate human-like narrative insights using template-based approach"""
    
    # Narrative templates for different scenarios
    templates = {
        "positive_trend": [
            f"📈 Great news! Global {measure.lower()} has been {trend_direction.lower()} by {trend_pct:.1f}% recently. ",
            f"🌍 {top_country['Country']} leads the pack with an impressive {top_country['OBS_VALUE']:.2f}, while {worst_country['Country']} shows potential for growth at {worst_country['OBS_VALUE']:.2f}. ",
            f"📊 The global average of {global_avg:.2f} across {countries_count} countries suggests overall positive momentum in this critical well-being indicator."
        ],
        "negative_trend": [
            f"⚠️ Concerning trend: {measure} has been {trend_direction.lower()} by {trend_pct:.1f}% recently. ",
            f"🏆 Despite challenges, {top_country['Country']} maintains strong performance at {top_country['OBS_VALUE']:.2f}, while {worst_country['Country']} needs urgent attention at {worst_country['OBS_VALUE']:.2f}. ",
            f"📊 The global average of {global_avg:.2f} indicates systemic challenges requiring coordinated policy interventions."
        ],
        "stable_trend": [
            f"📊 {measure} shows stability with minimal change in recent periods. ",
            f"🏆 {top_country['Country']} continues to excel at {top_country['OBS_VALUE']:.2f}, while {worst_country['Country']} remains at {worst_country['OBS_VALUE']:.2f}. ",
            f"📊 With a global average of {global_avg:.2f}, maintaining current levels while addressing disparities could yield significant improvements."
        ]
    }
    
    # Determine trend type
    if "Rising" in trend_direction:
        trend_type = "positive_trend"
    elif "Falling" in trend_direction:
        trend_type = "negative_trend"
    else:
        trend_type = "stable_trend"
    
    # Generate contextual insights
    insights = []
    if global_avg > top_country['OBS_VALUE'] * 0.8:
        insights.append("🌐 Most countries are performing relatively well, indicating effective global policies.")
    elif global_avg < worst_country['OBS_VALUE'] * 1.2:
        insights.append("🚨 Significant disparities exist, highlighting the need for targeted interventions.")
    else:
        insights.append("📈 There's room for improvement across the board, with clear leaders to learn from.")
    
    # Combine narrative
    narrative_parts = templates[trend_type].copy()
    narrative_parts.extend(insights)
    
    return "".join(narrative_parts)

app = dash.Dash(__name__)
server = app.server

# Enhanced CSS with mobile responsiveness and interactive effects
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            * { box-sizing: border-box; }
            
            body { 
                font-family: 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                margin: 0;
                padding: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #f5576c 75%, #4facfe 100%);
                background-size: 400% 400%;
                animation: gradientShift 15s ease infinite;
                min-height: 100vh;
            }
            
            @keyframes gradientShift {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }
            
            .dashboard-header { 
                background: linear-gradient(135deg, rgba(102, 126, 234, 0.9) 0%, rgba(118, 75, 162, 0.9) 50%, rgba(240, 147, 251, 0.9) 100%);
                backdrop-filter: blur(15px);
                border: 1px solid rgba(255,255,255,0.3);
                color: white; 
                padding: 30px; 
                border-radius: 20px; 
                margin-bottom: 25px;
                text-align: center;
                box-shadow: 0 12px 40px rgba(0,0,0,0.2);
                position: relative;
                overflow: hidden;
            }
            
            .dashboard-header::before {
                content: '';
                position: absolute;
                top: -50%;
                left: -50%;
                width: 200%;
                height: 200%;
                background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent);
                animation: shimmer 3s infinite;
            }
            
            @keyframes shimmer {
                0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
                100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
            }
            
            .dashboard-header h1 {
                color: white !important;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                position: relative;
                z-index: 1;
            }
            
            .dashboard-header p {
                color: rgba(255,255,255,0.9) !important;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
                position: relative;
                z-index: 1;
            }
            
            .filter-container { 
                background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(248,249,250,0.95) 100%);
                backdrop-filter: blur(15px);
                padding: 25px; 
                border-radius: 20px; 
                margin-bottom: 25px;
                border: 1px solid rgba(102, 126, 234, 0.2);
                box-shadow: 0 12px 40px rgba(0,0,0,0.15);
                position: relative;
                overflow: hidden;
            }
            
            .filter-container::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 3px;
                background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #f5576c, #4facfe);
                background-size: 300% 100%;
                animation: gradientMove 4s ease infinite;
            }
            
            @keyframes gradientMove {
                0%, 100% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
            }
            
            .filter-container h3 {
                color: #495057 !important;
                font-weight: 600;
                margin-bottom: 20px;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
            }
            
            .filter-item {
                background: rgba(255,255,255,0.7);
                border-radius: 12px;
                padding: 15px;
                border: 1px solid rgba(102, 126, 234, 0.1);
                transition: all 0.3s ease;
                backdrop-filter: blur(5px);
            }
            
            .filter-item:hover {
                background: rgba(255,255,255,0.9);
                border-color: rgba(102, 126, 234, 0.3);
                transform: translateY(-2px);
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.2);
            }
            
            .filter-item label {
                color: #495057 !important;
                font-weight: 600;
                margin-bottom: 8px;
                display: block;
            }
            
            .summary-card { 
                background: rgba(255,255,255,0.95);
                backdrop-filter: blur(10px);
                padding: 20px; 
                border-radius: 15px; 
                box-shadow: 0 4px 20px rgba(0,0,0,0.1); 
                margin: 8px;
                border: 1px solid rgba(255,255,255,0.2);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                cursor: pointer;
                position: relative;
                overflow: hidden;
            }
            
            .summary-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: -100%;
                width: 100%;
                height: 100%;
                background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
                transition: left 0.5s;
            }
            
            .summary-card:hover {
                transform: translateY(-8px) scale(1.02);
                box-shadow: 0 12px 40px rgba(0,0,0,0.15);
            }
            
            .summary-card:hover::before {
                left: 100%;
            }
            
            .summary-card.positive-trend {
                border-left: 5px solid #28a745;
                background: linear-gradient(135deg, rgba(40, 167, 69, 0.1) 0%, rgba(255,255,255,0.95) 100%);
            }
            
            .summary-card.negative-trend {
                border-left: 5px solid #dc3545;
                background: linear-gradient(135deg, rgba(220, 53, 69, 0.1) 0%, rgba(255,255,255,0.95) 100%);
            }
            
            .summary-card.neutral-trend {
                border-left: 5px solid #6c757d;
                background: linear-gradient(135deg, rgba(108, 117, 125, 0.1) 0%, rgba(255,255,255,0.95) 100%);
            }
            
            .summary-container {
                display: flex;
                flex-wrap: wrap;
                margin-bottom: 25px;
                gap: 10px;
            }
            
            .tab-container {
                background: rgba(255,255,255,0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 25px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.1);
                border: 1px solid rgba(255,255,255,0.2);
            }
            
            .narrative-box {
                background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                border: 1px solid rgba(102, 126, 234, 0.3);
                border-radius: 15px;
                padding: 20px;
                margin: 15px 0;
                font-style: italic;
                line-height: 1.6;
                color: #495057;
            }
            
            /* Mobile Responsive Design */
            @media (max-width: 768px) {
                body { padding: 10px; }
                
                .dashboard-header { 
                    padding: 20px; 
                    margin-bottom: 15px;
                }
                
                .dashboard-header h1 { font-size: 1.8rem; }
                .dashboard-header p { font-size: 1rem; }
                
                .filter-container { 
                    padding: 15px; 
                    margin-bottom: 15px;
                }
                
                .filter-container > div {
                    flex-direction: column;
                }
                
                .filter-container > div > div {
                    width: 100% !important;
                    margin-right: 0 !important;
                    margin-bottom: 15px;
                }
                
                .summary-container {
                    flex-direction: column;
                    margin-bottom: 15px;
                }
                
                .summary-card {
                    width: 100%;
                    margin: 5px 0;
                }
                
                .tab-container {
                    padding: 15px;
                    margin: 10px 0;
                }
            }
            
            @media (max-width: 480px) {
                .dashboard-header h1 { font-size: 1.5rem; }
                .dashboard-header p { font-size: 0.9rem; }
                
                .summary-card {
                    padding: 15px;
                }
                
                .summary-card h4 { font-size: 1rem; }
                .summary-card h3, .summary-card h2 { font-size: 1.1rem; }
            }
            
            /* Animation for loading states */
            .loading {
                opacity: 0.7;
                pointer-events: none;
            }
            
            /* Custom scrollbar */
            ::-webkit-scrollbar {
                width: 8px;
            }
            
            ::-webkit-scrollbar-track {
                background: rgba(255,255,255,0.1);
                border-radius: 10px;
            }
            
            ::-webkit-scrollbar-thumb {
                background: rgba(255,255,255,0.3);
                border-radius: 10px;
            }
            
            ::-webkit-scrollbar-thumb:hover {
                background: rgba(255,255,255,0.5);
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

app.layout = html.Div([
    # Header
    html.Div([
        html.H1("🌍 Global Well-Being Dashboard", style={"margin": "0", "fontSize": "2.5rem"}),
        html.P("Advanced Analytics for Global Well-Being Indicators", style={"margin": "10px 0 0 0", "fontSize": "1.2rem", "opacity": "0.9"})
    ], className="dashboard-header"),
    
    # Filter Controls
    html.Div([
        html.H3("🎛️ Filter Controls", style={"marginBottom": "15px", "color": "#495057"}),
        html.Div([
            html.Div([
                html.Label("📊 Measure:", style={"fontWeight": "bold", "marginBottom": "5px"}),
                dcc.Dropdown(
                    id="measure-dropdown",
                    options=[{"label": m, "value": m} for m in df["Measure"].unique()],
                    value=df["Measure"].unique()[0],
                    style={"width": "100%"}
                )
            ], className="filter-item", style={"flex": "1", "minWidth": "200px", "marginRight": "15px"}),
            
            html.Div([
                html.Label("👥 Age Group:", style={"fontWeight": "bold", "marginBottom": "5px"}),
                dcc.Dropdown(
                    id="age-dropdown",
                    options=[{"label": age, "value": age} for age in unique_ages],
                    value="Total",
                    style={"width": "100%"}
                )
            ], className="filter-item", style={"flex": "0.8", "minWidth": "150px", "marginRight": "15px"}),
            
            html.Div([
                html.Label("⚥ Gender:", style={"fontWeight": "bold", "marginBottom": "5px"}),
                dcc.Dropdown(
                    id="sex-dropdown",
                    options=[{"label": sex, "value": sex} for sex in unique_sexes],
                    value="Total",
                    style={"width": "100%"}
                )
            ], className="filter-item", style={"flex": "0.8", "minWidth": "150px", "marginRight": "15px"}),
            
            html.Div([
                html.Label("🎓 Education:", style={"fontWeight": "bold", "marginBottom": "5px"}),
                dcc.Dropdown(
                    id="education-dropdown",
                    options=[{"label": edu, "value": edu} for edu in unique_educations],
                    value="Total",
                    style={"width": "100%"}
                )
            ], className="filter-item", style={"flex": "0.8", "minWidth": "150px", "marginRight": "15px"}),
            
            html.Div([
                html.Label("🌍 Countries:", style={"fontWeight": "bold", "marginBottom": "5px"}),
                dcc.Dropdown(
                    id="country-dropdown",
                    options=[{"label": country, "value": country} for country in unique_countries],
                    value=unique_countries[:5],  # Default to first 5 countries
                    multi=True,
                    style={"width": "100%"}
                )
            ], className="filter-item", style={"flex": "1", "minWidth": "200px"})
        ], className="filter-row", style={"display": "flex", "alignItems": "end", "flexWrap": "wrap", "gap": "10px"})
    ], className="filter-container"),
    
    # Summary Cards
    html.Div(id="summary-cards", className="summary-container"),
    
    # Tabs
    html.Div([
    dcc.Tabs(id="tabs", value="tab-map", children=[
            dcc.Tab(label="🗺️ World Map", value="tab-map"),
            dcc.Tab(label="📈 Trends", value="tab-trend"),
            dcc.Tab(label="📊 Correlations", value="tab-scatter"),
            dcc.Tab(label="🤖 AI Insights", value="tab-ai"),
        ], style={"marginBottom": "20px"}),
        html.Div(id="tabs-content", className="tab-container")
    ])
], style={"padding": "20px", "backgroundColor": "#f8f9fa", "minHeight": "100vh"})

# --- Callback for Summary Cards ---
@app.callback(
    Output("summary-cards", "children"),
    [Input("measure-dropdown", "value"),
     Input("age-dropdown", "value"),
     Input("sex-dropdown", "value"),
     Input("education-dropdown", "value"),
     Input("country-dropdown", "value")]
)
def update_summary_cards(measure, age, sex, education, countries):
    # Filter data based on selections
    filtered_df = df[
        (df["Measure"] == measure) &
        (df["Age"] == age) &
        (df["Sex"] == sex) &
        (df["Education"] == education) &
        (df["Country"].isin(countries) if countries else True)
    ]
    
    if filtered_df.empty:
        return html.Div("No data available for selected filters.")
    
    # Get latest year data
    latest_year = filtered_df["Year"].max()
    latest_data = filtered_df[filtered_df["Year"] == latest_year]
    
    # Calculate summary statistics
    global_avg = latest_data["OBS_VALUE"].mean()
    best_country = latest_data.loc[latest_data["OBS_VALUE"].idxmax()]
    worst_country = latest_data.loc[latest_data["OBS_VALUE"].idxmin()]
    
    # Calculate trend
    trend_data = filtered_df.groupby("Year")["OBS_VALUE"].mean().reset_index()
    if len(trend_data) > 1:
        trend_slope = trend_data["OBS_VALUE"].iloc[-1] - trend_data["OBS_VALUE"].iloc[0]
        trend_direction = "📈 Rising" if trend_slope > 0 else "📉 Falling"
        trend_pct = abs(trend_slope / trend_data["OBS_VALUE"].iloc[0] * 100)
    else:
        trend_direction = "📊 Stable"
        trend_pct = 0
    
    # Determine trend class for styling
    if "Rising" in trend_direction:
        trend_class = "positive-trend"
    elif "Falling" in trend_direction:
        trend_class = "negative-trend"
    else:
        trend_class = "neutral-trend"
    
    return [
        html.Div([
            html.H4(f"🌍 Global Average", style={"margin": "0", "color": "#495057"}),
            html.H2(f"{global_avg:.2f}", style={"margin": "5px 0", "color": "#667eea", "fontSize": "1.8rem"}),
            html.P(f"Latest: {latest_year}", style={"margin": "0", "fontSize": "0.9rem", "color": "#6c757d"}),
            html.Div([
                html.Span("📊", style={"fontSize": "2rem", "opacity": "0.3", "position": "absolute", "top": "10px", "right": "15px"})
            ], style={"position": "relative"})
        ], className=f"summary-card {trend_class}", style={"flex": "1", "minWidth": "200px", "position": "relative"}),
        
        html.Div([
            html.H4(f"🏆 Best Country", style={"margin": "0", "color": "#495057"}),
            html.H3(f"{best_country['Country']}", style={"margin": "5px 0", "color": "#28a745", "fontSize": "1.2rem"}),
            html.P(f"{best_country['OBS_VALUE']:.2f}", style={"margin": "0", "fontSize": "0.9rem", "color": "#6c757d"}),
            html.Div([
                html.Span("🥇", style={"fontSize": "2rem", "opacity": "0.3", "position": "absolute", "top": "10px", "right": "15px"})
            ], style={"position": "relative"})
        ], className="summary-card positive-trend", style={"flex": "1", "minWidth": "200px", "position": "relative"}),
        
        html.Div([
            html.H4(f"⚠️ Lowest Country", style={"margin": "0", "color": "#495057"}),
            html.H3(f"{worst_country['Country']}", style={"margin": "5px 0", "color": "#dc3545", "fontSize": "1.2rem"}),
            html.P(f"{worst_country['OBS_VALUE']:.2f}", style={"margin": "0", "fontSize": "0.9rem", "color": "#6c757d"}),
            html.Div([
                html.Span("📉", style={"fontSize": "2rem", "opacity": "0.3", "position": "absolute", "top": "10px", "right": "15px"})
            ], style={"position": "relative"})
        ], className="summary-card negative-trend", style={"flex": "1", "minWidth": "200px", "position": "relative"}),
        
        html.Div([
            html.H4(f"📊 Trend", style={"margin": "0", "color": "#495057"}),
            html.H3(f"{trend_direction}", style={"margin": "5px 0", "fontSize": "1.2rem", "color": "#28a745" if "Rising" in trend_direction else "#dc3545" if "Falling" in trend_direction else "#6c757d"}),
            html.P(f"{trend_pct:.1f}% change" if trend_pct > 0 else "Stable", 
                   style={"margin": "0", "fontSize": "0.9rem", "color": "#6c757d"}),
            html.Div([
                html.Span("📈" if "Rising" in trend_direction else "📉" if "Falling" in trend_direction else "📊", 
                         style={"fontSize": "2rem", "opacity": "0.3", "position": "absolute", "top": "10px", "right": "15px"})
            ], style={"position": "relative"})
        ], className=f"summary-card {trend_class}", style={"flex": "1", "minWidth": "200px", "position": "relative"})
    ]

# --- Enhanced Callbacks for each tab ---
@app.callback(
    Output("tabs-content", "children"),
    [Input("tabs", "value"),
     Input("measure-dropdown", "value"),
     Input("age-dropdown", "value"),
     Input("sex-dropdown", "value"),
     Input("education-dropdown", "value"),
     Input("country-dropdown", "value")]
)
def render_tab(tab, measure, age, sex, education, countries):
    # Filter data based on all selections
    filtered_df = df[
        (df["Measure"] == measure) &
        (df["Age"] == age) &
        (df["Sex"] == sex) &
        (df["Education"] == education) &
        (df["Country"].isin(countries) if countries else True)
    ]
    
    if filtered_df.empty:
        return html.Div([
            html.H3("No Data Available"),
            html.P("Please adjust your filter selections to view data.")
        ])
    
    if tab == "tab-map":
        # World Map with Viridis color scheme
        latest_year = filtered_df["Year"].max()
        map_data = filtered_df[filtered_df["Year"] == latest_year].groupby("Country")["OBS_VALUE"].mean().reset_index()
        
        fig = px.choropleth(
            map_data,
            locations="Country", 
            locationmode="country names",
            color="OBS_VALUE", 
            hover_name="Country",
            title=f"{measure} by Country ({latest_year})",
            color_continuous_scale="Viridis",
            height=600
        )
        fig.update_layout(
            template="plotly_white",
            title_font_size=20,
            geo=dict(bgcolor='rgba(0,0,0,0)')
        )
        return dcc.Graph(figure=fig)

    elif tab == "tab-trend":
        # Enhanced trend analysis
        if countries:
            trend_data = filtered_df.groupby(["Year", "Country"])["OBS_VALUE"].mean().reset_index()
            fig = px.line(
                trend_data, 
                x="Year", 
                y="OBS_VALUE", 
                color="Country",
                title=f"Trend Analysis: {measure}",
                height=500
            )
        else:
            # Global trend
            trend_data = filtered_df.groupby("Year")["OBS_VALUE"].mean().reset_index()
            fig = px.line(
                trend_data, 
                x="Year", 
                y="OBS_VALUE",
                title=f"Global Trend: {measure}",
                height=500
            )
            fig.add_scatter(
                x=trend_data["Year"], 
                y=trend_data["OBS_VALUE"],
                mode='markers+lines',
                name="Global Average",
                line=dict(width=4)
            )
        
        fig.update_layout(
            template="plotly_white",
            title_font_size=20,
            xaxis_title="Year",
            yaxis_title=measure
        )
        return dcc.Graph(figure=fig)

    elif tab == "tab-scatter":
        # Enhanced correlation analysis
        pivot_df = filtered_df.pivot_table(
            index=["Country", "Year"],
            columns="Measure", 
            values="OBS_VALUE"
        ).reset_index()
        
        measures = [m for m in pivot_df.columns if m not in ["Country", "Year"]]
        
        if len(measures) >= 2:
            # Create correlation matrix
            corr_data = pivot_df[measures].corr()
            
            fig = px.imshow(
                corr_data,
                title="Correlation Matrix Between Measures",
                color_continuous_scale="Viridis",
                aspect="auto"
            )
            fig.update_layout(
                template="plotly_white",
                title_font_size=20,
                height=500
            )
            return dcc.Graph(figure=fig)
        else:
            return html.Div([
                html.H3("Correlation Analysis"),
                html.P("Need at least 2 different measures to show correlations. Please select different measures or check data availability.")
            ])

    elif tab == "tab-ai":
        # Enhanced AI Insights
        latest_year = filtered_df["Year"].max()
        latest_data = filtered_df[filtered_df["Year"] == latest_year]
        
        if latest_data.empty:
            return html.Div("No data available for AI insights.")
        
        # Top and bottom performers
        top_performers = latest_data.nlargest(3, "OBS_VALUE")
        bottom_performers = latest_data.nsmallest(3, "OBS_VALUE")
        
        # Trend analysis
        trend_data = filtered_df.groupby("Year")["OBS_VALUE"].mean().reset_index()
        if len(trend_data) > 1:
            recent_trend = trend_data["OBS_VALUE"].iloc[-1] - trend_data["OBS_VALUE"].iloc[-2]
            long_trend = trend_data["OBS_VALUE"].iloc[-1] - trend_data["OBS_VALUE"].iloc[0]
            
            trend_insight = []
            if recent_trend > 0:
                trend_insight.append("📈 Recent improvement")
            else:
                trend_insight.append("📉 Recent decline")
                
            if long_trend > 0:
                trend_insight.append("📊 Long-term positive trend")
            else:
                trend_insight.append("📊 Long-term declining trend")
        else:
            trend_insight = ["📊 Insufficient data for trend analysis"]
        
        # Statistical insights
        std_dev = latest_data["OBS_VALUE"].std()
        cv = std_dev / latest_data["OBS_VALUE"].mean() * 100
        
        if cv < 15:
            variability = "Low variability - countries perform similarly"
        elif cv < 30:
            variability = "Moderate variability - some differences between countries"
        else:
            variability = "High variability - significant differences between countries"
        
        # Generate LLM-like narrative
        countries_count = len(latest_data)
        narrative = generate_insight_narrative(
            measure, top_performers.iloc[0], bottom_performers.iloc[0], 
            latest_data['OBS_VALUE'].mean(), trend_insight[0] if trend_insight else "Stable",
            abs(trend_data["OBS_VALUE"].iloc[-1] - trend_data["OBS_VALUE"].iloc[0]) / trend_data["OBS_VALUE"].iloc[0] * 100 if len(trend_data) > 1 else 0,
            countries_count
        )
        
        return html.Div([
            html.H2("🤖 AI-Powered Insights", style={"color": "#667eea", "marginBottom": "20px"}),
            
            # LLM-like Narrative Box
            html.Div([
                html.H4("💭 Executive Summary", style={"color": "#667eea", "marginBottom": "10px"}),
                html.P(narrative, style={"margin": "0", "fontSize": "1rem"})
            ], className="narrative-box"),
            
            html.Div([
                html.Div([
                    html.H4("🏆 Top Performers", style={"color": "#28a745", "marginBottom": "10px"}),
                    html.Ul([
                        html.Li([
                            html.Strong(f"{row['Country']}: "),
                            f"{row['OBS_VALUE']:.2f}",
                            html.Span(f" (+{((row['OBS_VALUE'] - latest_data['OBS_VALUE'].mean()) / latest_data['OBS_VALUE'].mean() * 100):.1f}%)", 
                                     style={"color": "#28a745", "fontSize": "0.9rem", "marginLeft": "5px"})
                        ]) 
                        for _, row in top_performers.iterrows()
                    ], style={"listStyle": "none", "padding": "0"})
                ], style={"flex": "1", "marginRight": "20px"}),
                
                html.Div([
                    html.H4("⚠️ Areas for Improvement", style={"color": "#dc3545", "marginBottom": "10px"}),
                    html.Ul([
                        html.Li([
                            html.Strong(f"{row['Country']}: "),
                            f"{row['OBS_VALUE']:.2f}",
                            html.Span(f" ({((row['OBS_VALUE'] - latest_data['OBS_VALUE'].mean()) / latest_data['OBS_VALUE'].mean() * 100):.1f}%)", 
                                     style={"color": "#dc3545", "fontSize": "0.9rem", "marginLeft": "5px"})
                        ]) 
                        for _, row in bottom_performers.iterrows()
                    ], style={"listStyle": "none", "padding": "0"})
                ], style={"flex": "1"})
            ], style={"display": "flex", "marginBottom": "20px"}),
            
            html.Div([
                html.H4("📊 Trend Analysis", style={"color": "#667eea", "marginBottom": "10px"}),
                html.Ul([html.Li(insight, style={"marginBottom": "5px"}) for insight in trend_insight], 
                       style={"listStyle": "none", "padding": "0"})
            ], style={"marginBottom": "20px"}),
            
            html.Div([
                html.H4("📈 Statistical Insights", style={"color": "#6f42c1", "marginBottom": "10px"}),
                html.Div([
                    html.Div([
                        html.Strong("Global Average: "), 
                        f"{latest_data['OBS_VALUE'].mean():.2f}"
                    ], style={"marginBottom": "5px"}),
                    html.Div([
                        html.Strong("Standard Deviation: "), 
                        f"{std_dev:.2f}"
                    ], style={"marginBottom": "5px"}),
                    html.Div([
                        html.Strong("Coefficient of Variation: "), 
                        f"{cv:.1f}%"
                    ], style={"marginBottom": "5px"}),
                    html.Div([
                        html.Strong("Variability Assessment: "), 
                        variability
                    ])
                ], style={"backgroundColor": "rgba(108, 117, 125, 0.1)", "padding": "15px", "borderRadius": "10px"})
            ])
        ])

if __name__ == "__main__":
    try:
        print("🚀 Starting Global Well-Being Dashboard...")
        print("📊 Dashboard will be available at: http://localhost:8050")
        print("🛑 Press Ctrl+C to stop the server")
        app.run_server(host="0.0.0.0", port=8050, debug=True)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("💡 Try running: pip install -r requirements.txt")