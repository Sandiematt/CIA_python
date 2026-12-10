import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from PIL import Image

# =============================================================================
# CONFIG: Replace with your exam dataset filename OR upload live in the sidebar
# =============================================================================
DEFAULT_DATA_PATH = 'dataset.csv'
st.set_page_config(page_title='Universal Data Analytics Dashboard', layout='wide')
st.title('Universal Data Analytics Dashboard')
st.caption('Auto-wired Streamlit + Pandas + NumPy + Matplotlib + Geospatial Maps')

# -----------------------------------------------------------------------------
# 1. DATA LOADER (Supports CSV, Excel, or built-in fallback sample with lat/lon)
# -----------------------------------------------------------------------------
@st.cache_data
def load_data(uploaded_file, default_path):
    if uploaded_file is not None:
        if uploaded_file.name.endswith('.csv'):
            return pd.read_csv(uploaded_file), uploaded_file.name
        return pd.read_excel(uploaded_file), uploaded_file.name
    if default_path and os.path.exists(default_path):
        if default_path.endswith('.csv'):
            return pd.read_csv(default_path), default_path
        return pd.read_excel(default_path), default_path
    # Fallback sample dataset so every tab & map works immediately
    sample = pd.DataFrame({
        'ID': [101, 102, 103, 104, 105, 106],
        'Name': ['Anu', 'Rahul', 'Meera', 'John', 'Aisha', 'Vivek'],
        'Category': ['MCA', 'MCA', 'AIML', 'AIML', 'MSc', 'MSc'],
        'City': ['Bengaluru', 'Mysuru', 'Kochi', 'Chennai', 'Hyderabad', 'Pune'],
        'Metric_A': [85.0, 42.0, 92.0, 67.0, 78.0, 55.0],
        'Metric_B': [90.0, np.nan, 88.0, 72.0, 81.0, 49.0],
        'Metric_C': [78.0, 62.0, 95.0, np.nan, 84.0, 51.0],
        'latitude': [12.9716, 12.2958, 9.9312, 13.0827, 17.3850, 18.5204],
        'longitude': [77.5946, 76.6394, 76.2673, 80.2707, 78.4867, 73.8567]
    })
    return sample, 'Built-in Fallback Sample'

# -----------------------------------------------------------------------------
# 2. SIDEBAR: UPLOAD, MISSING-DATA STRATEGY & DYNAMIC FILTERS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header('1. Dataset Input')
    up_file = st.file_uploader('Upload CSV or Excel', type=['csv', 'xlsx'])
    raw_df, data_source = load_data(up_file, DEFAULT_DATA_PATH)
    st.info(f'Active Source: {data_source}')

    st.header('2. Missing Data Cleaning')
    clean_mode = st.selectbox('Missing Value Strategy', [
        'Keep Original', 'Drop Rows (dropna)', 'Fill Mean (Numeric) / Mode (Text)',
        'Fill Median (Numeric) / Mode (Text)', 'Fill Zero', 'Linear Interpolate'
    ])

df = raw_df.copy()
num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

# Apply selected Pandas missing-value strategy
if clean_mode == 'Drop Rows (dropna)':
    df = df.dropna()
elif clean_mode == 'Fill Zero':
    df = df.fillna(0)
elif clean_mode == 'Linear Interpolate':
    for c in num_cols:
        df[c] = df[c].interpolate()
elif clean_mode in ('Fill Mean (Numeric) / Mode (Text)', 'Fill Median (Numeric) / Mode (Text)'):
    for c in num_cols:
        fill_val = df[c].mean() if 'Mean' in clean_mode else df[c].median()
        df[c] = df[c].fillna(fill_val)
    for c in cat_cols:
        if not df[c].mode().empty:
            df[c] = df[c].fillna(df[c].mode()[0])

# Dynamic Sidebar Filters wired to whatever columns exist
filtered_df = df.copy()
with st.sidebar:
    st.header('3. Dynamic Filters')
    if cat_cols:
        filter_cat_col = st.selectbox('Filter Category Column', cat_cols)
        unique_vals = filtered_df[filter_cat_col].dropna().astype(str).unique().tolist()
        chosen_vals = st.multiselect(f'Select {filter_cat_col}', unique_vals, default=unique_vals)
        filtered_df = filtered_df[filtered_df[filter_cat_col].astype(str).isin(chosen_vals)]
    if num_cols:
        filter_num_col = st.selectbox('Filter Numeric Column', num_cols)
        col_clean = filtered_df[filter_num_col].dropna()
        if not col_clean.empty:
            lo_v, hi_v = float(col_clean.min()), float(col_clean.max())
            if lo_v < hi_v:
                r_lo, r_hi = st.slider(f'{filter_num_col} Range', lo_v, hi_v, (lo_v, hi_v))
                filtered_df = filtered_df[(filtered_df[filter_num_col] >= r_lo) & (filtered_df[filter_num_col] <= r_hi)]
    st.header('4. Optional Image Viewer')
    up_img = st.file_uploader('Upload Image (optional)', type=['png', 'jpg', 'jpeg'])

# -----------------------------------------------------------------------------
# 3. KPI HEADER ROW
# -----------------------------------------------------------------------------
k1, k2, k3, k4 = st.columns(4)
k1.metric('Filtered Rows', f'{len(filtered_df)} / {len(df)}')
k2.metric('Total Columns', len(df.columns))
k3.metric('Missing Cells', int(filtered_df.isnull().sum().sum()))
if num_cols and not filtered_df[num_cols[0]].dropna().empty:
    k4.metric(f'Mean ({num_cols[0]})', round(float(filtered_df[num_cols[0]].mean()), 2))
else:
    k4.metric('Numeric Columns', len(num_cols))
st.divider()

# -----------------------------------------------------------------------------
# 4. MAIN TABS: PANDAS | NUMPY | MATPLOTLIB (ALL PLOTS + 3D) | MAPS & CHARTS
# -----------------------------------------------------------------------------
tab_pd, tab_np, tab_plt, tab_map = st.tabs([
    'Pandas Explorer', 'NumPy Analytics', 'Matplotlib Studio (All + 3D)', 'Streamlit Charts & Maps'
])

# === TAB 1: PANDAS EXPLORER ===
with tab_pd:
    st.subheader('Filtered Dataset')
    st.dataframe(filtered_df, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader('Missing Values & Data Types')
        info_df = pd.DataFrame({'Dtype': filtered_df.dtypes.astype(str), 'Missing': filtered_df.isnull().sum()})
        st.table(info_df)
    with c2:
        st.subheader('Descriptive Statistics (df.describe)')
        st.dataframe(filtered_df.describe(include='all'), use_container_width=True)

    # Dynamic GroupBy & MultiIndex demonstration
    if cat_cols and num_cols:
        st.subheader('GroupBy Aggregation & MultiIndex')
        g_col = st.selectbox('Group By Column', cat_cols, key='pd_grp')
        agg_df = filtered_df.groupby(g_col)[num_cols].agg(['count', 'mean', 'min', 'max'])
        st.dataframe(agg_df, use_container_width=True)
        if len(cat_cols) >= 2:
            st.caption(f'MultiIndex Preview: ({cat_cols[0]}, {cat_cols[1]})')
            st.dataframe(filtered_df.set_index([cat_cols[0], cat_cols[1]]).head(10), use_container_width=True)

# === TAB 2: NUMPY ANALYTICS ===
with tab_np:
    if not num_cols or filtered_df.empty:
        st.warning('No numeric columns available for NumPy analytics.')
    else:
        clean_num = filtered_df[num_cols].dropna()
        mat = clean_num.to_numpy()                     # 2D NumPy ndarray
        st.subheader('2D Matrix Axis Aggregations (axis=0 Columns vs axis=1 Rows)')
        c1, c2 = st.columns(2)
        with c1:
            col_summary = pd.DataFrame({
                'Column': num_cols,
                'Mean (axis=0)': np.round(np.mean(mat, axis=0), 2),
                'Median': np.round(np.median(mat, axis=0), 2),
                'Std': np.round(np.std(mat, axis=0), 2),
                'Min': np.min(mat, axis=0),
                'Max': np.max(mat, axis=0)
            })
            st.dataframe(col_summary, use_container_width=True)
        with c2:
            row_avgs = np.round(np.mean(mat, axis=1), 2)
            st.write('Row-wise Mean (axis=1) sample:', row_avgs[:10])
            st.write('Matrix Shape:', mat.shape, '| Total Elements (size):', mat.size)

        st.subheader('Boolean Masking, any()/all() & argsort() Fancy Indexing')
        target_col = st.selectbox('Analyze Column with NumPy', num_cols, key='np_col')
        vec = filtered_df[target_col].dropna().to_numpy()
        if vec.size > 0:
            thresh = st.number_input('Mask Threshold (>=)', value=float(np.round(np.mean(vec), 2)))
            mask = vec >= thresh
            m1, m2, m3 = st.columns(3)
            m1.metric('Matching Count', int(np.sum(mask)))
            m2.metric('np.any(>= thresh)', str(bool(np.any(mask))))
            m3.metric('np.all(>= thresh)', str(bool(np.all(mask))))

            # Top-N using np.argsort()[::-1] + fancy indexing
            top_n = st.slider('Top N via argsort()', 1, min(10, len(vec)), min(3, len(vec)))
            valid_df = filtered_df.dropna(subset=[target_col]).reset_index(drop=True)
            top_idx = np.argsort(valid_df[target_col].to_numpy())[::-1][:top_n]
            st.write('Top Ranked Rows (Fancy Indexing):')
            st.dataframe(valid_df.iloc[top_idx], use_container_width=True)

            # Structured Array constructed dynamically
            label_vals = valid_df[cat_cols[0]].astype(str).to_numpy() if cat_cols else np.arange(len(valid_df)).astype(str)
            s_dtype = [('label', 'U25'), ('value', 'f4'), ('above_thresh', '?')]
            struct_arr = np.array(list(zip(label_vals, valid_df[target_col].to_numpy(), valid_df[target_col].to_numpy() >= thresh)), dtype=s_dtype)
            st.write('NumPy Structured Array (first 5 records):', struct_arr[:5])

# === TAB 3: MATPLOTLIB STUDIO (ALL 7 PLOTS + 3D) ===
with tab_plt:
    if filtered_df.empty:
        st.warning('No rows left after filtering.')
    else:
        p1, p2, p3 = st.columns(3)
        x_col = p1.selectbox('X-Axis Column', filtered_df.columns.tolist(), key='plt_x')
        y_col = p2.selectbox('Y-Axis (Numeric)', num_cols, key='plt_y') if num_cols else None
        bins_n = p3.slider('Histogram Bins', 3, 30, 8)

        if y_col:
            # Row 1: Line & Scatter
            r1c1, r1c2 = st.columns(2)
            with r1c1:
                fig, ax = plt.subplots()
                ax.plot(filtered_df[x_col].astype(str), filtered_df[y_col], marker='o', color='steelblue', label=y_col)
                ax.set_title(f'Line Plot: {y_col} vs {x_col}'); ax.set_xlabel(x_col); ax.set_ylabel(y_col)
                ax.tick_params(axis='x', rotation=45); ax.legend(); ax.grid(True)
                st.pyplot(fig); plt.close(fig)
            with r1c2:
                fig, ax = plt.subplots()
                sc_x = filtered_df[num_cols[0]] if len(num_cols) > 1 else np.arange(len(filtered_df))
                ax.scatter(sc_x, filtered_df[y_col], s=70, c='crimson', alpha=0.75)
                ax.set_title(f'Scatter Plot ({y_col})'); ax.set_ylabel(y_col); ax.grid(True)
                st.pyplot(fig); plt.close(fig)

            # Row 2: Bar & Histogram
            r2c1, r2c2 = st.columns(2)
            with r2c1:
                fig, ax = plt.subplots()
                if cat_cols:
                    bar_data = filtered_df.groupby(cat_cols[0])[y_col].mean().head(10)
                    ax.bar(bar_data.index.astype(str), bar_data.values, color='skyblue', edgecolor='black')
                    ax.set_title(f'Bar Plot: Mean {y_col} by {cat_cols[0]}')
                else:
                    ax.bar(np.arange(len(filtered_df[:15])), filtered_df[y_col].iloc[:15], color='skyblue', edgecolor='black')
                    ax.set_title(f'Bar Plot: {y_col}')
                ax.tick_params(axis='x', rotation=45)
                st.pyplot(fig); plt.close(fig)
            with r2c2:
                fig, ax = plt.subplots()
                ax.hist(filtered_df[y_col].dropna(), bins=bins_n, color='teal', edgecolor='black', alpha=0.75)
                ax.set_title(f'Histogram: {y_col}'); ax.set_xlabel(y_col); ax.set_ylabel('Frequency')
                ax.grid(axis='y', linestyle='--', alpha=0.6)
                st.pyplot(fig); plt.close(fig)

            # Row 3: Stem & Pie
            r3c1, r3c2 = st.columns(2)
            with r3c1:
                fig, ax = plt.subplots()
                stem_vals = filtered_df[y_col].dropna().iloc[:20]
                ax.stem(np.arange(len(stem_vals)), stem_vals, linefmt='b-', markerfmt='ro', basefmt='k-')
                ax.set_title(f'Stem Plot (first {len(stem_vals)} values of {y_col})')
                st.pyplot(fig); plt.close(fig)
            with r3c2:
                fig, ax = plt.subplots()
                if cat_cols:
                    pie_counts = filtered_df[cat_cols[0]].astype(str).value_counts().head(8)
                    ax.pie(pie_counts.values, labels=pie_counts.index, autopct='%1.1f%%', startangle=90)
                    ax.set_title(f'Pie Chart: {cat_cols[0]} Share')
                else:
                    ax.text(0.5, 0.5, 'No categorical column for Pie Chart', ha='center')
                st.pyplot(fig); plt.close(fig)

            # Row 4: Violin & 3D Scatter
            r4c1, r4c2 = st.columns(2)
            with r4c1:
                fig, ax = plt.subplots()
                v_cols = num_cols[:4]
                v_data = [filtered_df[c].dropna().to_numpy() for c in v_cols if len(filtered_df[c].dropna()) > 1]
                v_labels = [c for c in v_cols if len(filtered_df[c].dropna()) > 1]
                if v_data:
                    ax.violinplot(v_data, showmeans=True, showmedians=True)
                    ax.set_xticks(range(1, len(v_labels) + 1)); ax.set_xticklabels(v_labels, rotation=20)
                    ax.set_title('Violin Plot (Numeric Distributions)')
                else:
                    ax.text(0.5, 0.5, 'Need >= 2 values for Violin Plot', ha='center')
                st.pyplot(fig); plt.close(fig)
            with r4c2:
                fig = plt.figure()
                ax3d = fig.add_subplot(111, projection='3d')
                if len(num_cols) >= 3:
                    c3 = filtered_df[num_cols[:3]].dropna()
                    ax3d.scatter3D(c3[num_cols[0]], c3[num_cols[1]], c3[num_cols[2]], c=c3[num_cols[2]], cmap='viridis')
                    ax3d.set_xlabel(num_cols[0]); ax3d.set_ylabel(num_cols[1]); ax3d.set_zlabel(num_cols[2])
                    ax3d.set_title('3D Scatter Plot')
                elif len(num_cols) == 2:
                    c2 = filtered_df[num_cols[:2]].dropna()
                    ax3d.scatter3D(np.arange(len(c2)), c2[num_cols[0]], c2[num_cols[1]], c=c2[num_cols[1]], cmap='viridis')
                    ax3d.set_xlabel('Index'); ax3d.set_ylabel(num_cols[0]); ax3d.set_zlabel(num_cols[1])
                    ax3d.set_title('3D Scatter (Index + 2 Numeric Cols)')
                st.pyplot(fig); plt.close(fig)

# === TAB 4: STREAMLIT NATIVE CHARTS, MAPS & IMAGES ===
with tab_map:
    if num_cols and not filtered_df.empty:
        sc1, sc2 = st.columns(2)
        with sc1:
            st.subheader('Streamlit Line & Area Charts')
            st.line_chart(filtered_df[num_cols[:3]])
        with sc2:
            st.subheader('Streamlit Bar Chart')
            st.bar_chart(filtered_df[num_cols[:3]])

    # Auto-detect latitude & longitude columns for st.map()
    st.subheader('Geospatial Map (st.map)')
    lat_col = next((c for c in filtered_df.columns if c.lower() in ('lat', 'latitude')), None)
    lon_col = next((c for c in filtered_df.columns if c.lower() in ('lon', 'lng', 'long', 'longitude')), None)
    if lat_col and lon_col:
        map_df = filtered_df[[lat_col, lon_col]].dropna().rename(columns={lat_col: 'lat', lon_col: 'lon'})
        st.map(map_df)
    else:
        st.info('No latitude/longitude columns detected. Add columns named lat/lon (or latitude/longitude) to activate st.map().')

    if up_img is not None:
        st.subheader('Uploaded Image Display')
        st.image(Image.open(up_img), caption=up_img.name, width=400)
