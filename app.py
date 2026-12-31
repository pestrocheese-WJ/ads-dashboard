"""
Meta Ads x Website Funnel - Streamlit dashboard สำหรับผู้บริหาร

อ่านข้อมูลจากแท็บ Ads_x_Funnel ในชีตรายงาน (ที่ Apps Script อัปเดตทุกวัน)
รัน:  streamlit run app.py
"""
import base64
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------- ตั้งค่า ----------------
TAB = "Ads_x_Funnel"
WEBINAR_TAB = "Webinar_x_Ads"

LANG = "EN"

# ชื่อของแต่ละ step (step ใหม่ที่ไม่มีในนี้จะแสดงชื่อเดิม)
STEP_LABELS = {
    "EN": {"visit": "Site visits", "start": "Quiz starts", "answered": "Quiz answers",
           "complete": "Quiz completes", "lead": "Leads"},
}

TEXT = {
    "EN": dict(
        filters="Filters", view="View", daily="Daily", monthly="Monthly", range="Date range",
        campaign="Campaign", all_camp="All campaigns", refresh="Refresh data",
        updated="Data through {d} · auto-refreshes every 15 min",
        title="Meta Ads Performance Report", compare="vs. previous {n} days",
        same="No change", up="Up", down="Down", no_prev="Not enough history to compare",
        spend="Ad spend", clicks="Ad clicks", thb="THB", ppl="", cost_per="Cost per {r}",
        trend="{v} trend", spend_per="Spend per {u} (THB)", res_per="{r} per {u}",
        cpa_title="Cost per {r} (THB)", lower="Lower is better · gaps = no {r} that {u}",
        day="day", month="month", sec_funnel="Funnel & ad efficiency",
        funnel_title="From ad click to each step", funnel_note="% = share of ad clicks",
        by_ad="Cost per {r} by ad", top_best="Top = most efficient",
        no_res="Ads with spend but no {r} yet: ", sec_detail="Detailed figures",
        see_period="{v} figures", see_ad="Figures by ad", col_period_d="Date", col_period_m="Month",
        col_spend="Spend (THB)", col_cpa="Cost per person", col_camp="Campaign", col_ad="Ad",
        hover_cost="Cost {y} THB/person", hover_spend="Spend {s} THB",
        source="Source: Meta Ads (spend, ad clicks) and website tracking "
               "(people per step, unique per day)",
        result="Result", unknown="(unnamed)",
    ),
}
MONTHS = {
    "EN": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
}

# สีตามแบรนด์ Chana Consultant (navy) + เทา
BLUE = "#0E4C81"        # navy หลัก
BLUE_LIGHT = "#A9C1DA"  # navy อ่อน
NAVY_DARK = "#0A1F3D"
INK = "#1A1A1A"
MUTED = "#6B7280"
GRID = "#E9EDF2"
GOOD = "#008a17"
BAD = "#d63b3c"

st.set_page_config(page_title="Ads Report · Chana Consultant", layout="wide",
                   initial_sidebar_state="collapsed")


def logo_data_uri(color="#FFFFFF"):
    """โหลด logo.svg แล้วเปลี่ยนสีเป็นสีขาวสำหรับพื้น navy"""
    f = Path(__file__).with_name("logo.svg")
    if not f.exists():
        return None
    svg = f.read_text(encoding="utf-8").replace("#00274E", color)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


LOGO = logo_data_uri()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sarabun:wght@300;400;500;600;700&family=Libre+Caslon+Display&display=swap');
html, body, [class*="css"], .stMarkdown, .stDataFrame, button, input, label, p, div {
  font-family: 'Inter', 'Sarabun', sans-serif;
}
.stApp { background: #F7F9FC; color: #1A1A1A; color-scheme: light; }
[data-testid="stWidgetLabel"] p { color: #374151 !important; font-weight: 600; }
[data-baseweb="tag"] { background: #0E4C81 !important; }
.block-container { padding-top: 3.5rem; max-width: 1200px; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { display: none; }
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #E2E8F0; }
[data-testid="stSidebar"] h3 { font-size: .85rem !important;
  color: #0E4C81 !important; font-weight: 700 !important; }
h3 { font-weight: 600 !important; font-size: 1rem !important; color: #1A1A1A !important; }

.hero { background: linear-gradient(120deg, #0A1F3D 0%, #0E4C81 100%); border-radius: 6px;
  padding: 26px 30px 24px; margin-bottom: 18px; color: #fff; }
.hero .brand { font-family: 'Libre Caslon Display', Georgia, serif; font-size: 1.05rem; letter-spacing: .12em; }
.hero .logo { height: 44px; display: block; margin-bottom: 4px; }
.hero .brand small { display:block; font-family:'Inter',sans-serif; font-size:.55rem; letter-spacing:.42em; opacity:.8; margin-top:-2px; }
.hero h1 { color:#fff !important; font-weight: 700 !important; font-size: 1.9rem !important; margin: 14px 0 4px !important;
  padding: 0 !important; font-family: 'Inter','Sarabun',sans-serif !important; }
.hero .eyebrow { font-size: .72rem; letter-spacing: .16em; text-transform: uppercase; opacity: .85; font-weight: 600; }
.hero .range { font-size: .9rem; opacity: .85; margin-top: 2px; }

.kpi { background:#fff; border: 1px solid #E2E8F0; border-top: 3px solid #0E4C81; border-radius: 4px;
  padding: 14px 16px; height: 100%; }
.kpi .lbl { color: #374151; font-size: .78rem; font-weight: 600; letter-spacing: .02em; }
.kpi .val { color: #0A1F3D; font-size: 1.8rem; font-weight: 700; line-height: 1.3; }
.kpi .unit { color: #6B7280; font-size: .85rem; font-weight: 400; margin-left: 4px; }
.kpi .dl { font-size: .78rem; color: #6B7280; margin-top: 2px; }
.kpi .up { color: #008a17; } .kpi .down { color: #c62828; }

.sec { font-size: .85rem; color: #0E4C81;
  font-weight: 700; margin: 26px 0 4px; border-bottom: 1px solid #E2E8F0; padding-bottom: 6px; }
.note { color: #6B7280; font-size: .78rem; }
[data-testid="stPlotlyChart"] { background:#fff; border:1px solid #E2E8F0; border-radius:4px; padding:6px; }
[data-testid="stExpander"] { background:#fff; border-radius:4px; }
.stButton > button { background:#0E4C81; color:#fff; border:none; border-radius:3px; font-weight:600;
  font-size:.85rem; }
.stButton > button:hover { background:#0A1F3D; color:#fff; }
.stButton > button p, .stButton > button:hover p { color:#fff !important; }
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }

/* บังคับธีมสว่าง แม้มือถือเปิด dark mode หรือยังไม่มี .streamlit/config.toml */
[data-testid="stRadioOption"] p { color: #1A1A1A !important; }
[data-testid="stRadioOption"] > div > div:first-child { background-color: #fff !important; border: 2px solid #9AA8B8 !important; }
[data-testid="stRadioOption"][data-selected="true"] > div > div:first-child { background-color: #0E4C81 !important; border-color: #0E4C81 !important; }
[data-testid="stRadioOption"][data-selected="true"] > div > div:first-child > div { background-color: #fff !important; }
:is([data-testid="stSelectbox"], [data-testid="stMultiSelect"], [data-testid="stDateInput"]) [role="group"],
:is([data-testid="stSelectbox"], [data-testid="stMultiSelect"], [data-testid="stDateInput"]) input {
  background-color: #fff !important; color: #1A1A1A !important; -webkit-text-fill-color: #1A1A1A !important;
  border-color: #D5DCE5 !important; }
:is([data-testid="stSelectbox"], [data-testid="stMultiSelect"], [data-testid="stDateInput"]) svg { color: #6B7280 !important; }
[role="listbox"], [role="option"], [role="dialog"], [role="grid"], [role="grid"] *, [data-testid="stPopover"] {
  background-color: #fff !important; color: #1A1A1A !important; }
[role="option"][data-focused="true"], [role="option"]:hover, [role="option"][aria-selected="true"] { background-color: #EEF2F7 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p { color: #1A1A1A !important; }
[data-testid="stExpander"] details { background: #fff !important; border-color: #E2E8F0 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary:hover, [data-testid="stExpander"] details[open] > summary { background: #fff !important; }
[data-testid="stExpander"] summary svg { color: #6B7280 !important; }
[data-testid="stTable"] { overflow-x: auto; }
[data-testid="stTable"] table { background: #fff !important; color: #1A1A1A !important; font-size: .85rem; width: 100%; }
[data-testid="stTable"] th { background: #EEF2F7 !important; color: #0A1F3D !important; font-weight: 600; }
[data-testid="stTable"] td, [data-testid="stTable"] th { border-color: #E2E8F0 !important; }
[data-testid="stTable"] td { text-align: right; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-color: #E2E8F0 !important; }
@media (max-width: 640px) {
  .block-container { padding-left: .8rem !important; padding-right: .8rem !important; padding-top: 2.5rem !important; }
  .hero { padding: 18px 18px 16px; } .hero h1 { font-size: 1.35rem !important; line-height: 1.3 !important; }
  .hero .logo { height: 30px; } .hero .eyebrow { font-size: .62rem; } .hero .range { font-size: .8rem; }
  .kpi .val { font-size: 1.45rem; }
}
</style>
""", unsafe_allow_html=True)


def _secret(key, default=None):
    try:
        return st.secrets[key]
    except Exception:  # ไม่มีไฟล์ secrets.toml ก็ใช้ค่า default
        return default


REPORT_SHEET_ID = _secret("REPORT_SHEET_ID", "ใส่_ID_ชีตรายงาน")


# ---------------- โหลดข้อมูล ----------------
def read_tab(tab: str) -> pd.DataFrame:
    sa = _secret("gcp_service_account")
    if sa:
        import gspread  # แบบปลอดภัย: service account
        gc = gspread.service_account_from_dict(dict(sa))
        rows = gc.open_by_key(REPORT_SHEET_ID).worksheet(tab).get_all_values()
        return pd.DataFrame(rows[1:], columns=rows[0])
    url = (f"https://docs.google.com/spreadsheets/d/{REPORT_SHEET_ID}"   # แบบง่าย: แชร์ลิงก์ดูได้
           f"/gviz/tq?tqx=out:csv&sheet={quote(tab)}")
    return pd.read_csv(url, dtype=str)


@st.cache_data(ttl=900)  # รีเฟรชทุก 15 นาที
def load_webinar() -> pd.DataFrame:
    w = read_tab(WEBINAR_TAB)
    w.columns = [c.strip() for c in w.columns]
    w["date"] = pd.to_datetime(w["date"], errors="coerce")
    w = w.dropna(subset=["date"])
    for c in ["spend", "impressions", "link_clicks", "registrations", "paid", "revenue",
              "meta_purchases", "meta_purchase_value"]:
        if c not in w:
            w[c] = 0
        w[c] = pd.to_numeric(w[c].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
    for c in ["campaign_name", "ad_name", "ad_id"]:
        w[c] = w[c].fillna("").astype(str)
    w["from_ads"] = w["ad_id"].str.strip() != ""
    return w


@st.cache_data(ttl=900)  # รีเฟรชทุก 15 นาที
def load_data() -> pd.DataFrame:
    df = read_tab(TAB)

    df.columns = [c.strip() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    for c in ["spend", "impressions", "link_clicks"] + [c for c in df.columns if c.startswith("n_")]:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
    # วันที่มีคนเข้าเว็บแต่แอดไม่ได้ใช้เงิน ชื่อจะว่าง -> เติมจากแถวอื่นของ ad_id เดียวกัน
    for c in ["campaign_name", "ad_name"]:
        df[c] = df[c].fillna("").replace("(ไม่พบใน Meta)", "")
        if "ad_id" in df:
            names = df[df[c] != ""].groupby("ad_id")[c].agg(lambda x: x.mode().iat[0])
            df[c] = df[c].mask(df[c] == "", df["ad_id"].map(names)).fillna("")
        df[c] = df[c].replace("", "(unnamed)")
    return df


# ---------------- หน้า Webinar ----------------
def render_webinar():
    M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    try:
        w = load_webinar()
    except Exception as e:  # noqa: BLE001
        st.error("Could not load the Webinar_x_Ads tab. Run dailySync in Apps Script first.")
        st.caption(str(e))
        return
    empty = w.empty
    if empty:   # ยังไม่มีข้อมูล -> แสดงโครงหน้า (skeleton) ด้วยค่า 0 ช่วง 30 วันล่าสุด
        days = pd.date_range(pd.Timestamp.now(tz="Asia/Bangkok").normalize().tz_localize(None)
                             - pd.Timedelta(days=29), periods=30)
        w = pd.DataFrame({"date": days, "campaign_name": "", "ad_name": "", "ad_id": "",
                          "spend": 0.0, "impressions": 0.0, "link_clicks": 0.0,
                          "registrations": 0.0, "paid": 0.0, "revenue": 0.0,
                          "meta_purchases": 0.0, "meta_purchase_value": 0.0, "from_ads": False})

    hero = st.empty()
    min_d, max_d = w["date"].min().date(), w["date"].max().date()
    presets = ["Last 7 days", "Last 30 days", "This month", "Last month", "All time", "Custom"]
    with st.container(border=True):
        f1, f2, f3, f4 = st.columns([1.1, 1.3, 2, 1], vertical_alignment="bottom")
        monthly = f1.radio("View", ["Daily", "Monthly"], horizontal=True, key="w_view") == "Monthly"
        preset = f2.selectbox("Date range", presets, index=4, key="w_preset")
        camp_opts = sorted(c for c in w["campaign_name"].unique() if c and c != "(not from ads)")
        sel_camp = f3.multiselect("Campaign", camp_opts, placeholder="All campaigns", key="w_camp")
        if f4.button("Refresh data", width="stretch", key="w_refresh"):
            load_webinar.clear()
            st.rerun()
        first_this = max_d.replace(day=1)
        last_prev = first_this - timedelta(days=1)
        rng = {"Last 7 days": (max_d - timedelta(days=6), max_d),
               "Last 30 days": (max_d - timedelta(days=29), max_d),
               "This month": (first_this, max_d),
               "Last month": (last_prev.replace(day=1), last_prev),
               "All time": (min_d, max_d)}
        if preset == "Custom":
            d1, d2 = st.columns(2)
            s_d = d1.date_input("From", min_d, min_value=min_d, max_value=max_d, format="DD/MM/YYYY", key="w_from")
            e_d = d2.date_input("To", max_d, min_value=min_d, max_value=max_d, format="DD/MM/YYYY", key="w_to")
            s_d, e_d = min(s_d, e_d), max(s_d, e_d)
        else:
            s_d, e_d = rng[preset]
        s_d, e_d = max(s_d, min_d), min(e_d, max_d)
        st.caption(f"Data through {max_d:%d/%m/%Y} · auto-refreshes every 15 min")
    if empty:
        st.info("No data yet: the webinar ads have no recorded spend and there are no real registrations "
                "(test entries are excluded). Figures will fill in automatically.")

    hero.markdown(f"""<div class="hero">
      {f'<img class="logo" src="{LOGO}" alt="Chana Consultant">' if LOGO else '<div class="brand">CHANA<small>CONSULTANT</small></div>'}
      <h1>Webinar / USF Sales Report</h1>
      <div class="eyebrow">Meta Ads · Registrations · Payments</div>
      <div class="range">{s_d:%d/%m/%Y} – {e_d:%d/%m/%Y}</div>
    </div>""", unsafe_allow_html=True)

    cur = w[(w["date"].dt.date >= s_d) & (w["date"].dt.date <= e_d)]
    if sel_camp:   # เลือกแคมเปญ = นับเฉพาะคนที่ผูกกับแคมเปญนั้นได้ (ไม่รวมกลุ่มที่ไม่ทราบแอด)
        cur = cur[cur["campaign_name"].isin(sel_camp)]
    ads = cur[cur["from_ads"]]
    spend, clicks = cur["spend"].sum(), cur["link_clicks"].sum()
    reg_all, paid_all, rev_all = cur["registrations"].sum(), cur["paid"].sum(), cur["revenue"].sum()
    reg_ads, paid_ads, rev_ads = ads["registrations"].sum(), ads["paid"].sum(), ads["revenue"].sum()

    def tile(label, val, unit="", sub=""):
        return (f'<div class="kpi"><div class="lbl">{label}</div>'
                f'<div class="val">{val}<span class="unit">{unit}</span></div>'
                f'<div class="dl">{sub or "&nbsp;"}</div></div>')

    def money(x):
        return f"{x:,.0f}"

    def per(a, b):
        return money(a / b) if b else "-"

    row1 = [
        tile("Ad spend", money(spend), "THB"),
        tile("Ad clicks", money(clicks)),
        tile("Registrations", money(reg_all), "", f"{money(reg_ads)} from ads"),
        tile("Paid", money(paid_all), "", f"{money(paid_ads)} from ads"),
    ]
    # ยังผูกกับแอดไม่ได้ (ไม่มี ad ID) -> ใช้ยอดรวมทั้งหมดแทน และบอกไว้ใต้ตัวเลข
    blended = (reg_ads + paid_ads) == 0 and (reg_all + paid_all) > 0
    r_base, p_base, v_base = (reg_all, paid_all, rev_all) if blended else (reg_ads, paid_ads, rev_ads)
    note = "all registrations (no ad ID yet)" if blended else "ads only"
    row2 = [
        tile("Revenue", money(rev_all), "THB", f"{money(rev_ads)} THB from ads"),
        tile("Cost per registration", per(spend, r_base), "THB" if spend and r_base else "",
             note if spend else "no ad spend yet"),
        tile("Cost per sale", per(spend, p_base), "THB" if spend and p_base else "",
             (note if p_base else ("no sales linked to ads yet" if paid_all else "no paid sales yet"))
             if spend else "no ad spend yet"),
        tile("ROAS", f"{v_base / spend:.2f}x" if spend and v_base else "-", "",
             (("revenue ÷ spend" + (" (all sales)" if blended else " (from ads)")) if v_base
              else ("no sales linked to ads yet" if paid_all else "no revenue yet"))
             if spend else "no ad spend yet"),
    ]
    m_pur, m_val = cur["meta_purchases"].sum(), cur["meta_purchase_value"].sum()
    row3 = [
        tile("Purchases (Meta)", money(m_pur), "", "website purchases reported by Meta Pixel"),
        tile("Purchase value (Meta)", money(m_val), "THB", "reported by Meta Pixel"),
        tile("Cost per purchase (Meta)", per(spend, m_pur), "THB" if spend and m_pur else "", "matches Ads Manager"),
        tile("ROAS (Meta)", f"{m_val / spend:.2f}x" if spend and m_val else "-", "", "purchase value ÷ spend"),
    ]
    for r in (row1, row2, row3):
        for col, html in zip(st.columns(4), r):
            col.markdown(html, unsafe_allow_html=True)
        st.write("")

    # แนวโน้ม
    per_ = cur["date"].dt.to_period("M").dt.to_timestamp() if monthly else cur["date"]
    agg = cur.assign(p=per_).groupby("p")[["spend", "link_clicks", "registrations", "paid", "revenue"]].sum().sort_index()
    labels = ([f"{M[d.month - 1]} {d.year}" for d in agg.index] if monthly
              else [f"{M[d.month - 1]} {d.day}" for d in agg.index])

    def bars(y, name, unit):
        fig = go.Figure(go.Bar(x=labels, y=y, marker_color=BLUE,
                               hovertemplate=f"%{{x}}<br>{name} %{{y:,.0f}} {unit}<extra></extra>"))
        fig.update_layout(height=260, margin=dict(l=8, r=8, t=8, b=8), plot_bgcolor="white",
                          paper_bgcolor="white", showlegend=False, bargap=0.35, barcornerradius=4,
                          font=dict(family="Inter, Sarabun, sans-serif", color=INK, size=13))
        fig.update_xaxes(showgrid=False, type="category", tickfont=dict(color=MUTED))
        top = float(y.max() or 0)
        fig.update_yaxes(gridcolor=GRID, zeroline=False, tickformat=",.0f", tickfont=dict(color=MUTED),
                         rangemode="tozero", **({"dtick": 1, "range": [0, max(top, 1) * 1.15]} if top <= 5 else {}))
        return fig

    unit_word = "month" if monthly else "day"
    st.markdown(f'<div class="sec">{"Monthly" if monthly else "Daily"} trend</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    for col, (field, title, unit) in zip((c1, c2, c3), [
            ("spend", f"Spend per {unit_word} (THB)", "THB"),
            ("registrations", f"Registrations per {unit_word}", ""),
            ("revenue", f"Revenue per {unit_word} (THB)", "THB")]):
        with col:
            st.markdown(f"### {title}")
            st.plotly_chart(bars(agg[field], title, unit), width="stretch", config={"displayModeBar": False})

    # funnel (เฉพาะที่มาจากแอด)
    st.markdown('<div class="sec">Funnel from ads</div>', unsafe_allow_html=True)
    stages, vals = ["Ad clicks", "Registrations", "Paid"], [clicks, reg_ads, paid_ads]

    def pct(x):
        x *= 100
        return f"{x:.0f}%" if x >= 10 else (f"{x:.1f}%" if x >= 1 else f"{x:.2f}%")

    txt = [f"{v:,.0f}" + ("" if i == 0 else f"  ({pct(v / vals[0]) if vals[0] else '-'})") for i, v in enumerate(vals)]
    fig = go.Figure(go.Bar(y=stages, x=vals, orientation="h", text=txt, textposition="outside",
                           cliponaxis=False, marker_color=[BLUE_LIGHT, BLUE, BLUE], textfont=dict(color=INK),
                           hovertemplate="%{y}: %{x:,.0f}<extra></extra>"))
    fig.update_layout(height=230, margin=dict(l=8, r=8, t=8, b=8), plot_bgcolor="white", paper_bgcolor="white",
                      showlegend=False, barcornerradius=4, font=dict(family="Inter, Sarabun, sans-serif", color=INK, size=13))
    fig.update_yaxes(autorange="reversed", tickfont=dict(color=INK, size=14))
    fig.update_xaxes(visible=False, range=[0, max(vals) * 1.35 if max(vals) else 1])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    if reg_all > reg_ads:
        st.markdown(f'<div class="note">{money(reg_all - reg_ads)} registration(s) could not be linked to an ad '
                    '(no ad ID in the "ที่มา" column, or came from another channel).</div>', unsafe_allow_html=True)

    # ตาราง
    st.markdown('<div class="sec">Detailed figures</div>', unsafe_allow_html=True)
    with st.expander("Figures by ad"):
        t = cur.groupby(["campaign_name", "ad_name"])[["spend", "link_clicks", "registrations", "paid", "revenue",
                                                       "meta_purchases", "meta_purchase_value"]].sum()
        t["Cost per registration"] = t["spend"] / t["registrations"].replace(0, pd.NA)
        t["Cost per sale"] = t["spend"] / t["paid"].replace(0, pd.NA)
        t = t.reset_index().rename(columns={"campaign_name": "Campaign", "ad_name": "Ad", "spend": "Spend (THB)",
                                            "link_clicks": "Ad clicks", "registrations": "Registrations",
                                            "paid": "Paid", "revenue": "Revenue (THB)",
                                            "meta_purchases": "Purchases (Meta)",
                                            "meta_purchase_value": "Purchase value (Meta)"})
        num = [c for c in t.columns if c not in ("Campaign", "Ad")]
        st.table(t.style.format({c: "{:,.0f}" for c in num}, na_rep="-").hide(axis="index"))
    with st.expander(f"{'Monthly' if monthly else 'Daily'} figures"):
        tb = agg.copy()
        tb.index = labels
        tb = tb.iloc[::-1].rename(columns={"spend": "Spend (THB)", "link_clicks": "Ad clicks",
                                           "registrations": "Registrations", "paid": "Paid", "revenue": "Revenue (THB)"})
        tb.index.name = "Month" if monthly else "Date"
        st.table(tb.style.format("{:,.0f}"))
    st.markdown('<div class="note">Source: Meta Ads (webinar / USF campaigns, excluding [SOL]) and the USF registration sheet. '
                'Paid = status "ชำระแล้ว". Revenue uses the Stripe amount, or the listed price if empty.</div>',
                unsafe_allow_html=True)


# ---------------- เลือกรายงาน ----------------
PAGE = st.segmented_control("Report", ["Assessment", "Webinar"], default="Assessment",
                            key="page", label_visibility="collapsed") or "Assessment"

if PAGE == "Webinar":
    render_webinar()
    st.stop()

try:
    df = load_data()
except Exception as e:  # noqa: BLE001
    st.error("Could not load data. Check REPORT_SHEET_ID and the sheet sharing settings.")
    st.caption(str(e))
    st.stop()

if df.empty:
    st.warning("No data yet.")
    st.stop()


# ---------------- ภาษา + ตัวกรอง ----------------
lang = LANG
T = TEXT[lang]
MON = MONTHS[lang]
UNIT_P = f" {T['ppl']}" if T["ppl"] else ""

step_cols = [c for c in df.columns if c.startswith("n_")]          # เรียงตามที่ script จัดไว้
step_names = {c: STEP_LABELS[lang].get(c[2:], c[2:]) for c in step_cols}
result = step_cols[-1] if step_cols else None                      # ผลลัพธ์หลัก = step สุดท้าย
result_name = step_names.get(result, T["result"])
r_low = result_name.lower()

hero_slot = st.empty()                     # หัวรายงาน (เติมหลังรู้ช่วงวันที่)

# ---------------- ตัวกรอง (อยู่บนหน้า ใช้ได้ทั้งคอมและมือถือ) ----------------
min_d, max_d = df["date"].min().date(), df["date"].max().date()
PRESETS = ["Last 7 days", "Last 30 days", "This month", "Last month", "All time", "Custom"]

with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.1, 1.3, 2, 1], vertical_alignment="bottom")
    view_key = f1.radio(T["view"], ["daily", "monthly"], horizontal=True,
                        format_func=lambda k: T[k], key="view")
    monthly = view_key == "monthly"
    view = T[view_key]
    preset = f2.selectbox(T["range"], PRESETS, index=4 if monthly else 1, key=f"preset_{view_key}")
    sel_camp = f3.multiselect(T["campaign"], sorted(df["campaign_name"].unique()),
                              placeholder=T["all_camp"], key="camp")
    if f4.button(T["refresh"], width="stretch"):
        load_data.clear()
        st.rerun()

    first_this = max_d.replace(day=1)
    last_prev = first_this - timedelta(days=1)
    ranges = {
        "Last 7 days": (max_d - timedelta(days=6), max_d),
        "Last 30 days": (max_d - timedelta(days=29), max_d),
        "This month": (first_this, max_d),
        "Last month": (last_prev.replace(day=1), last_prev),
        "All time": (min_d, max_d),
    }
    if preset == "Custom":                 # วันเริ่ม/วันจบแยกกัน แตะง่ายบนมือถือ
        d1, d2 = st.columns(2)
        start_d = d1.date_input("From", max(min_d, max_d - timedelta(days=29)), min_value=min_d,
                                max_value=max_d, format="DD/MM/YYYY", key="from")
        end_d = d2.date_input("To", max_d, min_value=min_d, max_value=max_d,
                              format="DD/MM/YYYY", key="to")
        if end_d < start_d:
            start_d, end_d = end_d, start_d
    else:
        start_d, end_d = ranges[preset]
    start_d, end_d = max(start_d, min_d), min(end_d, max_d)
    st.caption(T["updated"].format(d=f"{max_d:%d/%m/%Y}"))


def pick(d0, d1):
    m = (df["date"].dt.date >= d0) & (df["date"].dt.date <= d1)
    if sel_camp:
        m &= df["campaign_name"].isin(sel_camp)
    return df[m]


cur = pick(start_d, end_d)
span = (end_d - start_d).days + 1
prev_start = start_d - timedelta(days=span)
prev = pick(prev_start, start_d - timedelta(days=1))
# เทียบช่วงก่อนได้เฉพาะเมื่อมีข้อมูลเว็บครบทั้งช่วงก่อนหน้า (funnel เริ่มเก็บทีหลัง Meta)
_has_web = df[[c for c in df.columns if c.startswith("n_")]].sum(axis=1) > 0 if any(
    c.startswith("n_") for c in df.columns) else df["link_clicks"] > 0
data_start = df.loc[_has_web, "date"].min().date() if _has_web.any() else min_d
can_compare = prev_start >= data_start

# ---------------- หัวรายงาน ----------------
hero_slot.markdown(f"""<div class="hero">
  {f'<img class="logo" src="{LOGO}" alt="Chana Consultant">' if LOGO else '<div class="brand">CHANA<small>CONSULTANT</small></div>'}
  <h1>{T['title']}</h1>
  <div class="eyebrow">Ads Performance · Website Quiz Funnel</div>
  <div class="range">{start_d:%d/%m/%Y} – {end_d:%d/%m/%Y}{(" · " + T['compare'].format(n=span)) if can_compare else ""}</div>
</div>""", unsafe_allow_html=True)


# ---------------- KPI ----------------
def kpi(label, value, unit, cur_v, prev_v, lower_is_better=False, neutral=False):
    if not can_compare:
        prev_v = None
    if prev_v:
        pct = round((cur_v - prev_v) / prev_v * 100)
        if pct == 0:
            dl = T["same"]
        else:
            good = (pct < 0) if lower_is_better else (pct > 0)
            word = T["up"] if pct > 0 else T["down"]
            arrow = "▲" if pct > 0 else "▼"
            cls = "" if neutral else ("up" if good else "down")
            dl = f'<span class="{cls}">{arrow} {word} {abs(pct)}%</span>'
    else:
        dl = T["no_prev"]
    return (f'<div class="kpi"><div class="lbl">{label}</div>'
            f'<div class="val">{value}<span class="unit">{unit}</span></div>'
            f'<div class="dl">{dl}</div></div>')


def ratio(a, b):
    return a / b if b else 0


spend, pspend = cur["spend"].sum(), prev["spend"].sum()
clicks, pclicks = cur["link_clicks"].sum(), prev["link_clicks"].sum()
res, pres = (cur[result].sum(), prev[result].sum()) if result else (0, 0)
cpa, pcpa = ratio(spend, res), ratio(pspend, pres)
cost_label = T["cost_per"].format(r=r_low.rstrip("s"))

tiles = [
    kpi(T["spend"], f"{spend:,.0f}", T["thb"], spend, pspend, neutral=True),
    kpi(T["clicks"], f"{clicks:,.0f}", T["ppl"], clicks, pclicks),
]
if step_cols:
    first = step_cols[0]
    tiles.append(kpi(step_names[first], f"{cur[first].sum():,.0f}", T["ppl"], cur[first].sum(), prev[first].sum()))
if result and result != step_cols[0]:
    tiles.append(kpi(result_name, f"{res:,.0f}", T["ppl"], res, pres))
tiles.append(kpi(cost_label, f"{cpa:,.0f}" if cpa else "-", T["thb"], cpa, pcpa, lower_is_better=True))
for col, html in zip(st.columns(len(tiles)), tiles):
    col.markdown(html, unsafe_allow_html=True)

# ---------------- รวมตามวัน / เดือน ----------------
per = cur["date"].dt.to_period("M").dt.to_timestamp() if monthly else cur["date"]
agg = cur.assign(p=per).groupby("p")[["spend", "link_clicks"] + step_cols].sum().sort_index()
agg["cpa"] = agg["spend"] / agg[result].replace(0, pd.NA) if result else pd.NA
labels = ([f"{MON[d.month - 1]} {d.year}" for d in agg.index] if monthly
          else [f"{MON[d.month - 1]} {d.day}" for d in agg.index])
unit_word = T["month"] if monthly else T["day"]


def base_layout(fig, height=280, yfmt=",.0f", ysuffix=""):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8), plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family="Inter, Sarabun, sans-serif", color=INK, size=13),
        showlegend=False, bargap=0.35, barcornerradius=4,
        hoverlabel=dict(bgcolor="white", bordercolor="#ddd", font=dict(color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor="#d0d0d0", tickfont=dict(color=MUTED), type="category",
                     nticks=8 if not monthly else None)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED),
                     tickformat=yfmt, ticksuffix=ysuffix, rangemode="tozero")
    return fig


def bar_chart(y, name, unit):
    fig = go.Figure(go.Bar(x=labels, y=y, marker_color=BLUE, name=name,
                           hovertemplate=f"%{{x}}<br>{name} %{{y:,.0f}} {unit}<extra></extra>"))
    base_layout(fig)
    top = float(pd.to_numeric(y, errors="coerce").max() or 0)
    if top <= 5:                       # ตัวเลขน้อย ๆ ให้แกนเป็นจำนวนเต็ม ไม่ซ้ำ 0 0 1 1
        fig.update_yaxes(dtick=1, range=[0, max(top, 1) * 1.15])
    return fig


# แถวกราฟ 3 ตัว: เงิน / ผลลัพธ์ / ต้นทุน  (แยกกราฟ ไม่ใช้แกนคู่)
st.markdown(f'<div class="sec">{T["trend"].format(v=view)}</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"### {T['spend_per'].format(u=unit_word)}")
    st.plotly_chart(bar_chart(agg["spend"], T["spend"], T["thb"]), width="stretch",
                    config={"displayModeBar": False})
with c2:
    st.markdown(f"### {T['res_per'].format(r=result_name, u=unit_word)}")
    st.plotly_chart(bar_chart(agg[result] if result else agg["link_clicks"], result_name, T["ppl"]),
                    width="stretch", config={"displayModeBar": False})
with c3:
    st.markdown(f"### {cost_label} ({T['thb']})")
    fig = go.Figure(go.Scatter(
        x=labels, y=agg["cpa"], mode="lines+markers", line=dict(color=BLUE, width=2),
        marker=dict(size=8, color=BLUE, line=dict(color="white", width=2)), connectgaps=False,
        hovertemplate="%{x}<br>" + T["hover_cost"].format(y="%{y:,.0f}") + "<extra></extra>"))
    st.plotly_chart(base_layout(fig), width="stretch", config={"displayModeBar": False})
    st.markdown(f'<div class="note">{T["lower"].format(u=unit_word, r=r_low)}</div>',
                unsafe_allow_html=True)

st.write("")

# ---------------- funnel + รายแอด ----------------
st.markdown(f'<div class="sec">{T["sec_funnel"]}</div>', unsafe_allow_html=True)
left, right = st.columns([1, 1])

with left:
    st.markdown(f"### {T['funnel_title']}")
    stages = [T["clicks"]] + [step_names[c] for c in step_cols]
    vals = [clicks] + [cur[c].sum() for c in step_cols]
    def pct(x):                        # ทศนิยมตามขนาด: 79% / 4.5% / 0.45%
        x *= 100
        return f"{x:.0f}%" if x >= 10 else (f"{x:.1f}%" if x >= 1 else f"{x:.2f}%")

    txt = [f"{v:,.0f}{UNIT_P}" + ("" if i == 0 else f"  ({pct(ratio(v, vals[0]))})")
           for i, v in enumerate(vals)]
    step_rate = ["" if i == 0 else f"<br>{pct(ratio(v, vals[i - 1]))} of {stages[i - 1].lower()}"
                 for i, v in enumerate(vals)]
    fig = go.Figure(go.Bar(
        y=stages, x=vals, orientation="h", text=txt, textposition="outside", cliponaxis=False,
        marker_color=[BLUE_LIGHT] + [BLUE] * len(step_cols), textfont=dict(color=INK),
        customdata=step_rate,
        hovertemplate="%{y}: %{x:,.0f}" + UNIT_P + "%{customdata}<extra></extra>"))
    base_layout(fig, height=60 + 52 * len(stages))
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)", type="category",
                     tickfont=dict(color=INK, size=14))
    fig.update_xaxes(visible=False, type="linear", range=[0, max(vals) * 1.35 if max(vals) else 1])
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.markdown(f'<div class="note">{T["funnel_note"]}</div>', unsafe_allow_html=True)

with right:
    st.markdown(f"### {T['by_ad'].format(r=r_low.rstrip('s'))}")
    by_ad = cur.groupby("ad_name")[["spend", "link_clicks"] + step_cols].sum()
    by_ad = by_ad[by_ad["spend"] > 0]
    if result is not None and not by_ad.empty:
        by_ad["cpa"] = by_ad["spend"] / by_ad[result].replace(0, pd.NA)
        has = by_ad.dropna(subset=["cpa"]).sort_values("cpa")
        none = by_ad[by_ad["cpa"].isna()]
        short = [n if len(n) <= 26 else n[:25].rstrip() + "…" for n in has.index]
        fig = go.Figure(go.Bar(
            y=short, x=has["cpa"], orientation="h", marker_color=BLUE, hovertext=list(has.index),
            text=[f"{v:,.0f} {T['thb']}" for v in has["cpa"]], textposition="outside", cliponaxis=False,
            textfont=dict(color=INK),
            customdata=has[["spend", result]].values,
            hovertemplate=("%{hovertext}<br>" + T["hover_cost"].format(y="%{x:,.0f}") + "<br>"
                           + T["hover_spend"].format(s="%{customdata[0]:,.0f}")
                           + f"<br>{result_name} %{{customdata[1]:,.0f}}{UNIT_P}<extra></extra>")))
        base_layout(fig, height=60 + 48 * max(len(has), 1))
        fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)", type="category",
                         tickfont=dict(color=INK))
        fig.update_xaxes(visible=False, type="linear",
                         range=[0, has["cpa"].max() * 1.45 if len(has) else 1])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        msg = T["top_best"]
        if len(none):
            msg += " · " + T["no_res"].format(r=r_low) + ", ".join(none.index)
        st.markdown(f'<div class="note">{msg}</div>', unsafe_allow_html=True)

st.write("")

# ---------------- ตัวเลขละเอียด ----------------
st.markdown(f'<div class="sec">{T["sec_detail"]}</div>', unsafe_allow_html=True)
with st.expander(T["see_period"].format(v=view)):
    tbl = agg.drop(columns="cpa").copy()
    tbl[T["col_cpa"]] = agg["cpa"]
    tbl.index = labels
    tbl = tbl.iloc[::-1].rename(columns={"spend": T["col_spend"], "link_clicks": T["clicks"], **step_names})
    tbl.index.name = T["col_period_m"] if monthly else T["col_period_d"]
    st.table(tbl.style.format("{:,.0f}", na_rep="-"))

with st.expander(T["see_ad"]):
    t = cur.groupby(["campaign_name", "ad_name"])[["spend", "link_clicks"] + step_cols].sum()
    if result:
        t[T["col_cpa"]] = t["spend"] / t[result].replace(0, pd.NA)
    t = t.reset_index().rename(columns={"campaign_name": T["col_camp"], "ad_name": T["col_ad"],
                                        "spend": T["col_spend"], "link_clicks": T["clicks"], **step_names})
    num = [c for c in t.columns if c not in (T["col_camp"], T["col_ad"])]
    st.table(t.style.format({c: "{:,.0f}" for c in num}, na_rep="-").hide(axis="index"))

st.markdown(f'<div class="note">{T["source"]}</div>', unsafe_allow_html=True)
