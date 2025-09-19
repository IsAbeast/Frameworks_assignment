# cord19_explorer.py or in a notebook

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# Part 1: Data Loading and Basic Exploration

def load_data(path="metadata.csv"):
    try:
        df = pd.read_csv(path, low_memory=False)
        st.write("✓ metadata.csv loaded successfully.")
        return df
    except FileNotFoundError:
        st.write("✗ Error: metadata.csv not found. Please ensure it is in the working directory.")
        return None
    except Exception as e:
        st.write(f"✗ Error while loading data: {e}")
        return None

def explore_data(df):
    st.subheader("Data Exploration")
    st.write("Shape (rows, columns):", df.shape)
    st.write("Data types & non-null count:")
    st.write(df.dtypes)
    st.write("Missing values per column (top 10):")
    st.write(df.isnull().sum().sort_values(ascending=False).head(10))
    st.write("First few rows:")
    st.write(df.head())

# Part 2: Data Cleaning and Preparation

def clean_data(df):
    # Copy to avoid modifying original
    df2 = df.copy()
    
    # Convert publish_time to datetime
    df2['publish_time'] = pd.to_datetime(df2['publish_time'], errors='coerce')
    
    # Extract year
    df2['year'] = df2['publish_time'].dt.year
    
    # Drop rows missing title or publish_time
    df2 = df2.dropna(subset=['title', 'publish_time'])
    
    # Create abstract word count (fill NaN abstracts with empty string)
    df2['abstract'] = df2['abstract'].fillna("")
    df2['abstract_word_count'] = df2['abstract'].str.split().str.len()
    
    return df2

# Part 3: Data Analysis & Visualizations

def analyze_and_visualize(df):
    st.subheader("Analysis & Visualizations")
    sns.set(style="whitegrid")
    
    # Plot 1: Publications over time (by year)
    pub_by_year = df['year'].value_counts().sort_index()
    fig1, ax1 = plt.subplots(figsize=(10,5))
    ax1.bar(pub_by_year.index.dropna(), pub_by_year.values)
    ax1.set_title("Number of Publications by Year")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Count of Papers")
    plt.tight_layout()
    st.pyplot(fig1)
    
    # Plot 2: Top journals
    top_journals = df['journal'].value_counts().head(10)
    fig2, ax2 = plt.subplots(figsize=(10,5))
    sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax2, palette="viridis")
    ax2.set_title("Top 10 Journals Publishing COVID-19 Research")
    ax2.set_xlabel("Number of Papers")
    ax2.set_ylabel("Journal")
    plt.tight_layout()
    st.pyplot(fig2)
    
    # Plot 3: Histogram of abstract word count
    fig3, ax3 = plt.subplots(figsize=(10,5))
    ax3.hist(df['abstract_word_count'], bins=30, color='skyblue', edgecolor='black')
    ax3.set_title("Distribution of Abstract Word Counts")
    ax3.set_xlabel("Number of Words in Abstract")
    ax3.set_ylabel("Number of Papers")
    plt.tight_layout()
    st.pyplot(fig3)
    
    # Plot 4: Frequent words in titles (bar chart)
    # Using pandas only
    titles = df['title'].dropna().astype(str).str.lower()
    
    # split titles into words, explode, filter basic stopwords
    stopwords = set(["the","of","and","in","to","for","a","on","with","from","by","an","using","covid","covid-19","covid19"])
    words_series = titles.str.split().explode()
    words_series = words_series[~words_series.isin(stopwords)]
    
    word_counts = words_series.value_counts().head(15)
    
    fig4, ax4 = plt.subplots(figsize=(10,6))
    sns.barplot(x=word_counts.values, y=word_counts.index, ax=ax4, palette="mako")
    ax4.set_title("Top 15 Frequent Words in Paper Titles")
    ax4.set_xlabel("Count")
    ax4.set_ylabel("Word")
    plt.tight_layout()
    st.pyplot(fig4)
    
    # Plot 5: Source distribution (e.g. source_x column)
    if 'source_x' in df.columns:
        top_sources = df['source_x'].value_counts().head(10)
        fig5, ax5 = plt.subplots(figsize=(10,5))
        sns.barplot(x=top_sources.values, y=top_sources.index, ax=ax5, palette="cubehelix")
        ax5.set_title("Top Sources of Papers (source_x)")
        ax5.set_xlabel("Count")
        ax5.set_ylabel("Source")
        plt.tight_layout()
        st.pyplot(fig5)
    else:
        st.write("Column 'source_x' not found, skipping source distribution plot.")

# Part 4: Streamlit App

def app():
    st.title("CORD-19 Metadata Explorer")
    st.write("Simple exploration using only pandas, matplotlib, seaborn, and streamlit.")
    
    df = load_data()
    if df is None:
        st.write("Cannot proceed without data.")
        return
    
    explore_data(df)
    df_clean = clean_data(df)
    analyze_and_visualize(df_clean)
    
    # Interactive filter by year
    st.subheader("Filter by Year")
    years = df_clean['year'].dropna().unique()
    if len(years) > 0:
        min_year = int(years.min())
        max_year = int(years.max())
        year_range = st.slider("Select publication year range", min_year, max_year, (min_year, max_year))
        
        filtered = df_clean[(df_clean['year'] >= year_range[0]) & (df_clean['year'] <= year_range[1])]
        st.write(f"Papers in range {year_range[0]} to {year_range[1]}: {filtered.shape[0]}")
        st.write(filtered[['title','journal','year','abstract_word_count']].head(10))
    else:
        st.write("No year data available to filter on.")

if _name_ == "_main_":
    # If running via streamlit run, this will run the app
    app()