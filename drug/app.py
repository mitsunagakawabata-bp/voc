import streamlit as st
import pandas as pd
import altair as alt

# ページ設定
st.set_page_config(page_title="Scam Tweet Dashboard", layout="wide")

# ==========================
# データ読み込み
# ==========================
@st.cache_data
def load_data():
    df = pd.read_csv("drug/scam_tweet_samples.csv", parse_dates=["timestamp"])
    df["date"] = df["timestamp"].dt.date
    urgency_order = ["高", "中", "低"]
    df["urgency"] = pd.Categorical(df["urgency"], categories=urgency_order, ordered=True)
    return df

df = load_data()

# ==========================
# サイドバー: 全体フィルタ
# ==========================
st.sidebar.header("🔍 全体フィルタ")

# 日付範囲フィルタ
date_min = df["date"].min()
date_max = df["date"].max()
date_range = st.sidebar.slider(
    "日付範囲",
    min_value=date_min,
    max_value=date_max,
    value=(date_min, date_max)
)

# パターンフィルタ
patterns = df["pattern"].unique().tolist()
selected_patterns = st.sidebar.multiselect("パターン", patterns, default=patterns)

# 緊急度フィルタ（追加）
urgencies = df["urgency"].cat.categories.tolist()
selected_urgencies = st.sidebar.multiselect("緊急度", urgencies, default=urgencies)

# フィルタ適用
df_filt = df[
    (df["date"] >= date_range[0]) &
    (df["date"] <= date_range[1]) &
    (df["pattern"].isin(selected_patterns)) &
    (df["urgency"].isin(selected_urgencies))
]

# ==========================
# 左右に並べるレイアウト
# ==========================
st.subheader("投稿数の推移とクロス集計")

col1, col2 = st.columns(2)

# ---- 左: Urgency別 投稿数推移 ----
with col1:
    st.markdown("### Urgency別 投稿数の推移（積み上げ棒グラフ）")

    urg_trend = (
        df_filt.groupby(["date", "urgency"]).size().reset_index(name="count")
    )

    chart = (
        alt.Chart(urg_trend)
        .mark_bar()
        .encode(
            x=alt.X("date:T", title="日付"),
            y=alt.Y("count:Q", title="投稿数"),
            color=alt.Color("urgency:N", sort=["高", "中", "低"], title="緊急度"),
            tooltip=["date", "urgency", "count"]
        )
        .properties(width="container", height=400)
    )
    st.altair_chart(chart, use_container_width=True)

# ---- 右: Urgency別 パターン クロス集計（タブ切り替え）----
with col2:
    st.markdown("### Urgency別 パターン投稿数（クロス集計）")

    tabs = st.tabs(["高", "中", "低"])

    for urgency, tab in zip(["高", "中", "低"], tabs):
        with tab:
            pivot = (
                df_filt[df_filt["urgency"] == urgency]
                .pivot_table(index="date", columns="pattern", values="tweet_id", aggfunc="count", fill_value=0)
            )
            st.dataframe(pivot, use_container_width=True)

# ==========================
# 日付選択フィルタ
# ==========================
st.sidebar.header("日付選択フィルタ")
selected_date = st.sidebar.date_input("対象日", value=date_min, min_value=date_min, max_value=date_max)

df_day = df_filt[df_filt["date"] == pd.to_datetime(selected_date).date()]

# ---- パターン別投稿数棒グラフ ----
st.subheader(f"{selected_date} の パターン別 投稿数")

pattern_bar = (
    df_day.groupby("pattern").size().reset_index(name="count")
)

bar_chart = (
    alt.Chart(pattern_bar)
    .mark_bar()
    .encode(
        x=alt.X("pattern:N", title="パターン"),
        y=alt.Y("count:Q", title="投稿数"),
        color="pattern:N",
        tooltip=["pattern", "count"]
    )
    .properties(width="container", height=400)
)
st.altair_chart(bar_chart, use_container_width=True)

# ---- 投稿一覧 ----
st.subheader(f"{selected_date} の投稿一覧")
st.dataframe(
    df_day[["timestamp", "user_id", "text", "location", "urgency", "pattern"]],
    use_container_width=True
)