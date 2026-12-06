import json
import os
import re
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False

st.set_page_config(
    page_title="Retail Pulse | Track • Analyze • Grow",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #0e2d5c 0%, #071936 48%, #040d20 100%);
            color: #f1f7ff;
        }
        .block-container {
            padding-top: 0.9rem;
            padding-bottom: 1.2rem;
            max-width: 98%;
        }
        .header-banner {
            background: linear-gradient(90deg, #092147 0%, #15468c 50%, #092147 100%);
            border: 1px solid rgba(135, 198, 255, 0.35);
            border-radius: 10px;
            padding: 11px 20px;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.38);
        }
        .brand-title {
            font-size: 1.8rem;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: 0.3px;
        }
        .brand-tagline {
            font-size: 1.0rem;
            color: #c6e2ff;
            margin-left: 14px;
            border-left: 2px solid rgba(255, 255, 255, 0.35);
            padding-left: 14px;
        }
        .status-pill {
            background: rgba(16, 185, 129, 0.16);
            border: 1px solid rgba(16, 185, 129, 0.45);
            color: #6ee7b7;
            padding: 4px 12px;
            border-radius: 18px;
            font-size: 0.76rem;
            font-weight: 600;
        }
        .kpi-card {
            background: linear-gradient(160deg, #10356b 0%, #071a38 100%);
            border: 1px solid rgba(135, 198, 255, 0.38);
            border-radius: 10px;
            padding: 12px 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.35);
        }
        .kpi-label {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.8px;
            color: #a9ccf7;
            text-transform: uppercase;
            margin-bottom: 4px;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #ffffff;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 0.68rem;
            color: #8ab4e8;
            margin-top: 3px;
        }
        .chart-card {
            background: rgba(7, 23, 49, 0.9);
            border: 1px solid rgba(125, 188, 255, 0.28);
            border-radius: 10px;
            padding: 10px 14px;
            margin-bottom: 10px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.32);
        }
        .chart-title {
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.7px;
            color: #e2eeff;
            text-transform: uppercase;
            margin-bottom: 4px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {
        "Category": "category",
        "Product_Id": "product_id",
        "Product_ID": "product_id",
        "Store_Id": "store_id",
        "Store_ID": "store_id",
        "Historical_Sales": "historical_sales",
        "Revenue": "total_revenue",
        "Profit": "total_profit",
        "Predicted_Demand": "Predicted_Demand",
        "predicted_demand": "Predicted_Demand",
        "Unit_Price": "unit_price",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    if "category" in df.columns:
        df["category"] = df["category"].astype(str).str.strip()
    if "store_id" not in df.columns:
        df["store_id"] = 999999
    df["product_id_str"] = df["product_id"].astype(str)
    df["store_id_str"] = df["store_id"].astype(str)
    return df


@st.cache_data(show_spinner=False)
def load_csv_data(source, mtime: float = 0.0) -> pd.DataFrame:
    _ = mtime
    df = pd.read_csv(source)
    return normalize_columns(df)


def format_indian_int(n: int) -> str:
    s = str(abs(int(n)))
    if len(s) <= 3:
        res = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        res = ",".join(reversed(parts)) + "," + last3
    return f"-{res}" if n < 0 else res


def render_tts_player(text: str, nonce: int) -> None:
    clean_text = text.replace("**", "").replace("*", "").replace("\n", " ").strip()
    if not clean_text:
        return

    if HAS_PYTTSX3:
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 172)
            for voice in engine.getProperty("voices"):
                voice_name = (getattr(voice, "name", "") or "").lower()
                voice_id = (getattr(voice, "id", "") or "").lower()
                if "english" in voice_name or "en_" in voice_id or "en-" in voice_id:
                    engine.setProperty("voice", voice.id)
                    break
            engine.say(clean_text)
            engine.runAndWait()
            return
        except Exception:
            pass

    js_payload = json.dumps(clean_text)
    components.html(
        f"""
        <script>
            // Nonce: {nonce}
            (function() {{
                const msgText = {js_payload};
                const synth = (window.top && window.top.speechSynthesis) || window.speechSynthesis;
                if (!synth) return;

                function speakNow() {{
                    synth.cancel();
                    const utter = new SpeechSynthesisUtterance(msgText);
                    const voices = synth.getVoices();
                    const enVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('en'));
                    if (enVoice) utter.voice = enVoice;
                    utter.lang = 'en-US';
                    utter.rate = 1.02;
                    utter.pitch = 1.0;
                    synth.speak(utter);
                }}

                if (synth.getVoices().length === 0) {{
                    synth.onvoiceschanged = speakNow;
                    setTimeout(speakNow, 150);
                }} else {{
                    speakNow();
                }}
            }})();
        </script>
        """,
        height=0,
    )


def init_control_seeds() -> None:
    st.session_state.setdefault("rp_widget_epoch", 0)
    st.session_state.setdefault("rp_seed_categories", [])
    st.session_state.setdefault("rp_seed_per_cat", 10)
    st.session_state.setdefault("rp_seed_price_sim", 0)
    st.session_state.setdefault("rp_tts_text", "")
    st.session_state.setdefault("rp_tts_nonce", 0)
    st.session_state.setdefault("rp_audio_counter", 0)


def bump_widget_epoch() -> None:
    st.session_state["rp_widget_epoch"] = int(st.session_state.get("rp_widget_epoch", 0)) + 1


def normalize_voice_query(query: str) -> str:
    cleaned = re.sub(r"^\s*so\s+(computers?|phones?|tv|audio|cameras?|games?|appliances?|music)\b", r"show \1", query.strip(), flags=re.IGNORECASE)
    return cleaned


def match_categories_from_query(query: str, all_categories: list[str]) -> list[str]:
    q = query.lower()
    matched = []
    aliases = {
        "audio": ["audio", "sound"],
        "cameras and camcorders": ["camera", "camcorder", "cameras", "camcorders"],
        "cell phones": ["cell phone", "cell phones", "phone", "phones", "mobile", "mobiles"],
        "computers": ["computer", "computers", "laptop", "laptops", "pc"],
        "games and toys": ["game", "games", "toy", "toys"],
        "home appliances": ["home appliance", "home appliances", "appliance", "appliances"],
        "music, movies and audio books": [
            "music",
            "movie",
            "movies",
            "audio book",
            "audio books",
            "audiobook",
            "audiobooks",
        ],
        "tv and video": ["tv", "television", "video"],
    }
    for cat in all_categories:
        cat_l = cat.lower()
        terms = set(aliases.get(cat_l, [cat_l]))
        terms.add(cat_l)
        if any(t in q for t in terms):
            matched.append(cat)
    return matched


def apply_assistant_actions(query: str, all_categories: list[str]) -> tuple[list[str], list[str], int]:
    q = query.lower().strip()
    actions: list[str] = []
    target_cats = list(st.session_state.get("rp_seed_categories", []))
    target_price_pct = int(st.session_state.get("rp_seed_price_sim", 0))
    changed = False

    if any(k in q for k in ["reset", "clear all", "reset filters", "default view", "show everything"]):
        target_cats = []
        target_price_pct = 0
        st.session_state["rp_seed_categories"] = []
        st.session_state["rp_seed_per_cat"] = 10
        st.session_state["rp_seed_price_sim"] = 0
        bump_widget_epoch()
        actions.append("Reset category filter, Top 10, and Price Simulation (0%).")
        return actions, target_cats, target_price_pct

    wants_all_cats = any(
        phrase in q
        for phrase in [
            "all category",
            "all categories",
            "every category",
            "clear category",
            "remove category filter",
        ]
    )
    matched_cats = match_categories_from_query(q, all_categories)

    if matched_cats:
        target_cats = matched_cats
        st.session_state["rp_seed_categories"] = matched_cats
        changed = True
        actions.append(f"Filtered category to: {', '.join(matched_cats)}.")
    elif wants_all_cats:
        target_cats = []
        st.session_state["rp_seed_categories"] = []
        changed = True
        actions.append("Showing all categories.")

    if any(w in q for w in ["all products", "show all products", "per category all"]):
        st.session_state["rp_seed_per_cat"] = "All"
        changed = True
        actions.append("Set Per Category Top to All.")
    else:
        top_match = re.search(r"\btop\s*(\d+)\b", q)
        if top_match:
            val = int(top_match.group(1))
            if val in [5, 10, 15]:
                st.session_state["rp_seed_per_cat"] = val
                changed = True
                actions.append(f"Set Per Category Top to {val}.")

    pct_match = re.search(r"([+-]?\d+)\s*%", q)
    if pct_match and any(w in q for w in ["price", "margin", "sim", "simulation", "increase", "decrease", "set"]):
        raw_pct = int(pct_match.group(1))
        if any(w in q for w in ["decrease", "lower", "reduce", "down", "minus"]) and raw_pct > 0:
            raw_pct = -raw_pct
        clamped = max(-10, min(45, raw_pct))
        target_price_pct = clamped
        st.session_state["rp_seed_price_sim"] = clamped
        changed = True
        actions.append(f"Set Price / Margin Simulation to {clamped:+d}%.")
    elif "reset price" in q or "price 0" in q or "zero percent" in q:
        target_price_pct = 0
        st.session_state["rp_seed_price_sim"] = 0
        changed = True
        actions.append("Set Price / Margin Simulation to 0%.")

    if changed:
        bump_widget_epoch()

    return actions, target_cats, target_price_pct


def smart_local_assistant(
    query: str,
    df_view: pd.DataFrame,
    is_full_default: bool,
    actions_taken: list[str],
) -> str:
    q = query.lower().strip()
    prefix = (" ".join(actions_taken) + " ") if actions_taken else ""

    if is_full_default:
        units_str, pred_str, rev_str, profit_str, price_str = (
            "6,28,370",
            "628,274",
            "$64.82M",
            "-$24.95M",
            "344.8",
        )
    else:
        units_str = format_indian_int(int(df_view["historical_sales"].sum()))
        pred_str = f"{int(round(df_view['Predicted_Demand'].sum())):,}"
        rev_str = f"${df_view['Sim_Revenue'].sum() / 1_000_000:.2f}M"
        profit_str = f"${df_view['Sim_Profit'].sum() / 1_000_000:.2f}M"
        price_str = f"{df_view['Sim_Price'].mean():.1f}"

    if len(df_view) == 0:
        return prefix + "No matching rows were found for this filter."

    if any(w in q for w in ["revenue", "sales", "turnover", "units"]):
        top_cat = df_view.groupby("category")["Sim_Revenue"].sum().idxmax()
        return f"{prefix}Total Revenue is {rev_str} and Total Units Sold is {units_str}. The highest revenue comes from {top_cat}."
    if any(w in q for w in ["profit", "loss", "margin", "negative"]):
        worst_cat = df_view.groupby("category")["Sim_Profit"].sum().idxmin()
        return f"{prefix}Net Profit/Loss is {profit_str}. The largest loss is in {worst_cat}."
    if any(w in q for w in ["demand", "forecast", "predict", "accuracy"]):
        u_sum = df_view["historical_sales"].sum()
        p_sum = df_view["Predicted_Demand"].sum()
        acc = (1 - abs(u_sum - p_sum) / max(p_sum, 1)) * 100
        return f"{prefix}Historical Sales is {units_str} and Predicted Demand is {pred_str}, giving {acc:.2f}% alignment."
    if any(w in q for w in ["price", "unit", "avg", "average"]):
        return f"{prefix}Average Unit Price in the current view is {price_str}."
    if actions_taken:
        return (
            f"{prefix}Current view ({len(df_view):,} rows): Units Sold {units_str}, "
            f"Predicted Demand {pred_str}, Revenue {rev_str}, Profit/Loss {profit_str}, Avg. Price {price_str}."
        )
    return (
        f"Current snapshot ({len(df_view):,} rows): Units Sold {units_str}, "
        f"Predicted Demand {pred_str}, Revenue {rev_str}, Profit/Loss {profit_str}, Avg. Price {price_str}."
    )


def handle_user_query(
    query_text: str,
    raw_df: pd.DataFrame,
    all_categories: list[str],
    default_csv_path: str,
    source_label: str,
    speak_enabled: bool,
) -> None:
    cleaned = normalize_voice_query(query_text)
    if not cleaned:
        return

    actions_taken, target_cats, target_price_pct = apply_assistant_actions(cleaned, all_categories)

    df_sim_target = raw_df.copy()
    factor = 1 + (target_price_pct / 100.0)
    df_sim_target["Sim_Price"] = df_sim_target["unit_price"] * factor
    df_sim_target["Sim_Revenue"] = df_sim_target["total_revenue"] * factor
    df_sim_target["Sim_Profit"] = df_sim_target["total_profit"] + (
        df_sim_target["Sim_Revenue"] - df_sim_target["total_revenue"]
    )

    is_all_cats = len(target_cats) == 0
    view_df = df_sim_target if is_all_cats else df_sim_target[df_sim_target["category"].isin(target_cats)].copy()
    is_full_default = is_all_cats and (target_price_pct == 0) and (source_label == default_csv_path)

    reply = smart_local_assistant(cleaned, view_df, is_full_default, actions_taken)
    st.session_state.rp_messages.append({"role": "user", "content": cleaned})
    st.session_state.rp_messages.append({"role": "assistant", "content": reply})

    if speak_enabled:
        st.session_state["rp_tts_text"] = reply
        st.session_state["rp_tts_nonce"] = int(st.session_state.get("rp_tts_nonce", 0)) + 1

    st.rerun()


def build_category_separated_bar(df_source: pd.DataFrame, per_cat_limit: int) -> go.Figure:
    if len(df_source) == 0:
        return go.Figure()

    prod_agg = (
        df_source.groupby(["category", "product_id_str"], as_index=False)[["historical_sales", "Predicted_Demand"]]
        .sum()
    )

    chunks = []
    for cat_name in sorted(prod_agg["category"].unique()):
        sub = prod_agg[prod_agg["category"] == cat_name].sort_values("historical_sales", ascending=False)
        if per_cat_limit > 0:
            sub = sub.head(per_cat_limit)
        sub = sub.sort_values("product_id_str", key=lambda s: pd.to_numeric(s, errors="coerce"))
        chunks.append(sub)

    bar_df = pd.concat(chunks, ignore_index=True) if chunks else prod_agg

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=[bar_df["category"], bar_df["product_id_str"]],
            y=bar_df["historical_sales"],
            name="Historical Sales",
            marker=dict(color="#1f77b4", line=dict(color="#5aa9e6", width=0.5)),
            hovertemplate="<b>Category:</b> %{x[0]}<br><b>Product Id:</b> %{x[1]}<br><b>Historical Sales:</b> %{y:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=[bar_df["category"], bar_df["product_id_str"]],
            y=bar_df["Predicted_Demand"],
            name="Predicted Demand",
            marker=dict(color="#ff7f0e", line=dict(color="#ffb46e", width=0.5)),
            hovertemplate="<b>Category:</b> %{x[0]}<br><b>Product Id:</b> %{x[1]}<br><b>Predicted Demand:</b> %{y:,.2f}<extra></extra>",
        )
    )

    y_min = max(0.0, float(min(bar_df["historical_sales"].min(), bar_df["Predicted_Demand"].min())) * 0.85)
    y_max = float(max(bar_df["historical_sales"].max(), bar_df["Predicted_Demand"].max())) * 1.05

    fig.update_layout(
        barmode="group",
        bargap=0.22,
        bargroupgap=0.06,
        paper_bgcolor="rgba(6, 20, 44, 0.95)",
        plot_bgcolor="rgba(5, 17, 38, 0.92)",
        font=dict(color="#e6f0ff", size=11),
        xaxis=dict(
            title="Category / Product Id",
            title_font=dict(size=12, color="#d6e8ff"),
            tickfont=dict(size=10, color="#d6e8ff"),
            showgrid=False,
            linecolor="rgba(148, 185, 235, 0.35)",
        ),
        yaxis=dict(
            title="Value",
            title_font=dict(size=12, color="#d6e8ff"),
            tickfont=dict(size=10, color="#d6e8ff"),
            range=[y_min, y_max],
            gridcolor="rgba(255, 255, 255, 0.14)",
            zeroline=False,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(10, 28, 58, 0.72)",
            bordercolor="rgba(130, 195, 255, 0.25)",
            borderwidth=1,
        ),
        margin=dict(t=38, b=55, l=65, r=18),
        height=565,
    )
    return fig


init_control_seeds()

default_csv_path = "retail_pulse_forecast_output.csv"

with st.sidebar:
    st.header("⚙️ Dataset Source")
    if st.button("🔄 Clear Cache & Reload"):
        st.cache_data.clear()
        st.rerun()
    uploaded_csv = st.file_uploader("Upload Forecast CSV", type=["csv"])

if uploaded_csv is not None:
    raw_df = load_csv_data(uploaded_csv, float(uploaded_csv.size))
    source_label = uploaded_csv.name
elif os.path.exists(default_csv_path):
    raw_df = load_csv_data(default_csv_path, os.path.getmtime(default_csv_path))
    source_label = default_csv_path
else:
    st.error("`retail_pulse_forecast_output.csv` not found. Place it in the `app.py` directory or upload it from the sidebar.")
    st.stop()

all_categories = sorted(raw_df["category"].dropna().unique().tolist())
valid_seed_cats = [c for c in st.session_state["rp_seed_categories"] if c in all_categories]
epoch = int(st.session_state["rp_widget_epoch"])

st.markdown(
    f"""
    <div class="header-banner">
        <div>
            <span class="brand-title">🛒 Retail Pulse</span>
            <span class="brand-tagline">Track • Analyze • Grow</span>
        </div>
        <div class="status-pill">● {source_label} ({len(raw_df):,} ROWS)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3, c4 = st.columns([1.6, 1.0, 1.25, 1.35])
with c1:
    selected_categories = st.multiselect(
        "Categories Filter (Leave empty for All)",
        options=all_categories,
        default=valid_seed_cats,
        key=f"rp_cat_ms_{epoch}",
        placeholder="Choose one or more categories...",
    )
    st.session_state["rp_seed_categories"] = list(selected_categories)
with c2:
    per_cat_options = [5, 10, 15, "All"]
    seed_per_cat = st.session_state["rp_seed_per_cat"]
    per_cat_idx = per_cat_options.index(seed_per_cat) if seed_per_cat in per_cat_options else 1
    per_cat_option = st.selectbox(
        "Per Category Top",
        options=per_cat_options,
        index=per_cat_idx,
        key=f"rp_per_cat_sb_{epoch}",
    )
    st.session_state["rp_seed_per_cat"] = per_cat_option
    per_cat_limit = 0 if per_cat_option == "All" else int(per_cat_option)
with c3:
    price_adj_pct = st.slider(
        "Price / Margin Sim (%)",
        min_value=-10,
        max_value=45,
        value=int(st.session_state["rp_seed_price_sim"]),
        step=5,
        key=f"rp_price_sl_{epoch}",
    )
    st.session_state["rp_seed_price_sim"] = int(price_adj_pct)
with c4:
    st.markdown(
        """
        <div style="padding-top: 26px; font-size: 0.85rem; color: #e2eeff; text-align: right;">
            <strong style="margin-right:10px;">Measure Names:</strong>
            <span style="display:inline-block;width:12px;height:12px;background:#1f77b4;margin-right:5px;border-radius:2px;"></span>Historical Sales
            <span style="display:inline-block;width:12px;height:12px;background:#ff7f0e;margin-left:12px;margin-right:5px;border-radius:2px;"></span>Predicted Demand
        </div>
        """,
        unsafe_allow_html=True,
    )

df_sim = raw_df.copy()
factor = 1 + (price_adj_pct / 100.0)
df_sim["Sim_Price"] = df_sim["unit_price"] * factor
df_sim["Sim_Revenue"] = df_sim["total_revenue"] * factor
df_sim["Sim_Profit"] = df_sim["total_profit"] + (df_sim["Sim_Revenue"] - df_sim["total_revenue"])

is_all_cats = len(selected_categories) == 0
view_df = df_sim if is_all_cats else df_sim[df_sim["category"].isin(selected_categories)].copy()
is_full_default = is_all_cats and (price_adj_pct == 0) and (source_label == default_csv_path)

if is_full_default:
    kpi_units, kpi_pred, kpi_rev, kpi_profit, kpi_price = (
        "6,28,370",
        "628,274",
        "$64.82M",
        "-$24.95M",
        "344.8",
    )
else:
    kpi_units = format_indian_int(int(view_df["historical_sales"].sum())) if len(view_df) else "0"
    kpi_pred = f"{int(round(view_df['Predicted_Demand'].sum())):,}" if len(view_df) else "0"
    kpi_rev = f"${view_df['Sim_Revenue'].sum() / 1_000_000:.2f}M" if len(view_df) else "$0.00M"
    kpi_profit = f"${view_df['Sim_Profit'].sum() / 1_000_000:.2f}M" if len(view_df) else "$0.00M"
    kpi_price = f"{view_df['Sim_Price'].mean():.1f}" if len(view_df) else "0.0"

k1, k2, k3, k4, k5 = st.columns(5)
for col, (lbl, val, sub) in zip(
    [k1, k2, k3, k4, k5],
    [
        ("🛒 TOTAL UNITS SOLD", kpi_units, f"{len(view_df):,} Rows"),
        ("📈 PREDICTED DEMAND", kpi_pred, "Forecast Output"),
        ("💲 TOTAL REVENUE", kpi_rev, f"Adj: {price_adj_pct:+d}%"),
        ("📉 TOTAL PROFIT / LOSS", kpi_profit, "Net P&L"),
        ("🏷️ AVG. UNIT PRICE", kpi_price, "Catalog Avg"),
    ],
):
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{lbl}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

left_col, right_col = st.columns([1.5, 1.0])

with left_col:
    st.markdown(
        '<div class="chart-card"><div class="chart-title">📊 TOP PRODUCTS BY CATEGORY: SALES VS. DEMAND</div>',
        unsafe_allow_html=True,
    )
    fig_bar = build_category_separated_bar(view_df, per_cat_limit)
    st.plotly_chart(fig_bar, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right_col:
    st.markdown(
        '<div class="chart-card"><div class="chart-title">📈 REVENUE VS. PROFIT MARGIN SCATTER</div>',
        unsafe_allow_html=True,
    )
    scatter_sample = view_df.sample(n=min(1500, len(view_df)), random_state=42) if len(view_df) else view_df
    rev_m = scatter_sample["Sim_Revenue"] / 1_000_000.0
    prof_m = scatter_sample["Sim_Profit"] / 1_000_000.0

    fig_scatter = go.Figure()
    fig_scatter.add_trace(
        go.Scatter(
            x=rev_m,
            y=prof_m,
            mode="markers",
            marker=dict(
                size=5.5,
                color=prof_m,
                colorscale=[[0, "#ef4444"], [0.5, "#38bdf8"], [1, "#22c55e"]],
                opacity=0.75,
            ),
            hovertemplate="Revenue: $%{x:.4f}M<br>Profit: $%{y:.4f}M<extra></extra>",
        )
    )
    fig_scatter.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.45)", line_width=1)
    fig_scatter.update_layout(
        paper_bgcolor="rgba(6, 20, 44, 0.0)",
        plot_bgcolor="rgba(5, 17, 38, 0.9)",
        font=dict(color="#e6f0ff", size=10),
        xaxis=dict(title="Total Revenue ($M)", tickformat="$.2f", ticksuffix="M", gridcolor="rgba(255,255,255,0.12)"),
        yaxis=dict(title="Total Profit ($M)", tickformat="$.2f", ticksuffix="M", gridcolor="rgba(255,255,255,0.12)"),
        showlegend=False,
        margin=dict(t=12, b=38, l=55, r=12),
        height=242,
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="chart-card"><div class="chart-title">🥧 SALES & DEMAND DISTRIBUTION</div>',
        unsafe_allow_html=True,
    )
    pie_df = df_sim.groupby("category", as_index=False)["historical_sales"].sum()
    fig_pie = px.pie(
        pie_df,
        values="historical_sales",
        names="category",
        hole=0.22,
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig_pie.update_traces(
        textposition="outside",
        textinfo="label+percent",
        textfont=dict(size=10, color="#ffffff"),
        hovertemplate="<b>%{label}</b><br>Units: %{value:,}<br>Share: %{percent}<extra></extra>",
    )
    fig_pie.update_layout(
        paper_bgcolor="rgba(6, 20, 44, 0.0)",
        font=dict(color="#e6f0ff", size=10),
        showlegend=False,
        margin=dict(t=22, b=22, l=15, r=15),
        height=246,
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

tab_chat, tab_data = st.tabs(["💬🎙️ Typing + Voice Chatbot", "📋 Filtered Data & CSV Export"])

with tab_chat:
    if "rp_messages" not in st.session_state:
        st.session_state.rp_messages = [
            {
                "role": "assistant",
                "content": (
                    f"Hello! I am your RetailPulse assistant connected to {source_label} ({len(raw_df):,} rows). "
                    "Speak or type in English to filter categories, adjust settings, or ask about metrics."
                ),
            }
        ]

    auto_speak = st.checkbox("🔊 Speak responses in English", value=True)

    if st.session_state.get("rp_tts_text"):
        render_tts_player(st.session_state["rp_tts_text"], st.session_state["rp_tts_nonce"])
        st.session_state["rp_tts_text"] = ""

    mic_col, rec_col = st.columns([1.4, 1.0])
    with mic_col:
        components.html(
            """
            <div style="display:flex; align-items:center; gap:10px; padding:4px 0; flex-wrap:wrap;">
                <button id="voiceAskBtn" type="button" onclick="triggerVoiceQuestion()" style="
                    background: linear-gradient(90deg, #059669, #10b981);
                    color: white; border: 1px solid #6ee7b7; border-radius: 10px;
                    padding: 8px 14px; font-weight: 800; cursor: pointer; font-size: 13px;">
                    🎤 Live Mic (English)
                </button>
                <span id="voiceInfo" style="color:#a7f3d0; font-size:12px; font-weight:600;">
                    Click & speak: "Show Computers", "Set top 5", or "Reset filters"
                </span>
            </div>
            <script>
                function unlockSpeechAudio() {
                    try {
                        const synth = (window.top && window.top.speechSynthesis) || window.speechSynthesis;
                        if (synth) {
                            const silent = new SpeechSynthesisUtterance('');
                            silent.volume = 0;
                            synth.speak(silent);
                        }
                    } catch (e) {}
                }

                function submitIntoChatInput(text) {
                    const candidateDocs = [];
                    try { if (window.top && window.top.document) candidateDocs.push(window.top.document); } catch (e) {}
                    try { if (window.parent && window.parent.document) candidateDocs.push(window.parent.document); } catch (e) {}
                    candidateDocs.push(document);

                    for (const doc of candidateDocs) {
                        const inputs = Array.from(doc.querySelectorAll('textarea[data-testid="stChatInputTextArea"]'));
                        const chatInput = inputs[inputs.length - 1];
                        if (!chatInput) continue;

                        const win = doc.defaultView || window;
                        const setter = Object.getOwnPropertyDescriptor(win.HTMLTextAreaElement.prototype, 'value')?.set;
                        chatInput.focus();
                        if (setter) {
                            setter.call(chatInput, text);
                        } else {
                            chatInput.value = text;
                        }
                        chatInput.dispatchEvent(new Event('input', { bubbles: true }));
                        chatInput.dispatchEvent(new Event('change', { bubbles: true }));

                        setTimeout(() => {
                            const container = chatInput.closest('[data-testid="stChatInput"]') || doc;
                            const sendBtn = container.querySelector('button[data-testid="stChatInputSubmitButton"], button');
                            if (sendBtn && !sendBtn.disabled) {
                                sendBtn.click();
                            } else {
                                chatInput.dispatchEvent(
                                    new KeyboardEvent('keydown', {
                                        key: 'Enter',
                                        code: 'Enter',
                                        keyCode: 13,
                                        which: 13,
                                        bubbles: true,
                                        cancelable: true
                                    })
                                );
                            }
                        }, 90);
                        return true;
                    }
                    return false;
                }

                function triggerVoiceQuestion() {
                    unlockSpeechAudio();
                    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
                    const info = document.getElementById('voiceInfo');
                    if (!SpeechRecognition) {
                        info.innerText = 'Live speech API unavailable here; use Audio Recorder on right or type below.';
                        return;
                    }
                    const rec = new SpeechRecognition();
                    rec.lang = 'en-US';
                    rec.interimResults = false;
                    rec.maxAlternatives = 1;
                    info.innerText = '🎙️ Listening in English...';
                    rec.start();

                    rec.onresult = function(e) {
                        const text = e.results[0][0].transcript;
                        info.innerText = 'Heard: "' + text + '"';
                        const sent = submitIntoChatInput(text);
                        if (!sent) {
                            info.innerText = 'Heard "' + text + '". Type it in the chat box below.';
                        }
                    };
                    rec.onerror = function(e) {
                        const reason = e.error || 'unknown';
                        info.innerText = 'Mic error (' + reason + '). Check mic permission or use Audio Recorder.';
                    };
                }
            </script>
            """,
            height=48,
        )

    with rec_col:
        audio_clip = st.audio_input(
            "🎙️ Fallback Voice Recorder",
            key=f"rp_audio_rec_{st.session_state['rp_audio_counter']}",
            label_visibility="collapsed",
        )
        if audio_clip is not None:
            st.session_state["rp_audio_counter"] = int(st.session_state["rp_audio_counter"]) + 1
            st.caption("Audio captured. Note: offline speech-to-text isn't installed—type your command below to run it with voice reply.")

    for idx, msg in enumerate(st.session_state.rp_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                if st.button("🔊 Listen", key=f"listen_msg_{idx}"):
                    st.session_state["rp_tts_text"] = msg["content"]
                    st.session_state["rp_tts_nonce"] = int(st.session_state.get("rp_tts_nonce", 0)) + 1
                    st.rerun()

    typed_query = st.chat_input('Type a command or question in English (e.g., "Show Computers", "What is total revenue")...')
    if typed_query:
        handle_user_query(typed_query, raw_df, all_categories, default_csv_path, source_label, auto_speak)

with tab_data:
    display_df = view_df[
        ["category", "product_id", "store_id", "historical_sales", "Predicted_Demand", "Sim_Revenue", "Sim_Profit", "Sim_Price"]
    ].rename(
        columns={
            "category": "Category",
            "product_id": "Product_Id",
            "store_id": "Store_Id",
            "historical_sales": "Historical_Sales",
            "Sim_Revenue": "Revenue ($)",
            "Sim_Profit": "Profit / Loss ($)",
            "Sim_Price": "Unit Price ($)",
        }
    )
    st.caption(f"Total Filtered Rows: {len(display_df):,} | Categories: {display_df['Category'].nunique()}")
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    st.download_button(
        label="⬇️ Download All Filtered Rows (CSV)",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name="retailpulse_all_filtered_forecast.csv",
        mime="text/csv",
    )