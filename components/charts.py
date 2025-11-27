import plotly.express as px
import pandas as pd
from datetime import datetime

def bar_severity(scores):
    # scores: dict source->score
    df = pd.DataFrame({"source": list(scores.keys()), "score": list(scores.values())})
    fig = px.bar(df, x="source", y="score", title="Threat Severity Comparison")
    return fig

def line_daily(dates_counts):
    # dates_counts: dict date->count
    df = pd.DataFrame({"date": list(dates_counts.keys()), "count": list(dates_counts.values())})
    df['date'] = pd.to_datetime(df['date'])
    fig = px.line(df, x='date', y='count', title="Daily Threat Queries")
    return fig

def pie_categories(cat_counts):
    df = pd.DataFrame({"category": list(cat_counts.keys()), "count": list(cat_counts.values())})
    fig = px.pie(df, names='category', values='count', title="Threat Category Distribution")
    return fig

def heatmap_matrix(matrix_df):
    # matrix_df: pandas dataframe pivoted (index, columns, values)
    fig = px.imshow(matrix_df, labels=dict(x="Category", y="Day", color="Count"), title="Heatmap of Threats")
    return fig
