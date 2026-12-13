"""
Meta Ads x Website Funnel - Streamlit dashboard (สำหรับผู้บริหาร)

อ่านข้อมูลจากแท็บ Ads_x_Funnel ในชีตรายงาน (ที่ Apps Script อัปเดตทุกวัน)
รัน:  streamlit run app.py
"""
from datetime import timedelta
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------- ตั้งค่า ----------------
# ID ของ "ชีตรายงานใหม่" (ไม่ใช่ชีต NS Quiz Leads) ดูได้จาก URL: /spreadsheets/d/<ID>/edit
def _secret(key, default=None):
    try:
        return st.secrets[key]
    except Exception:  # ไม่มีไฟล์ secrets.toml ก็ใช้ค่า default
        return default


REPORT_SHEET_ID = _secret("REPORT_SHEET_ID", "ใส่_ID_ชีตรายงาน")
TAB = "Ads_x_Funnel"

# ชื่อภาษาไทยของแต่ละ step (step ใหม่ที่ไม่มีในนี้จะแสดงชื่อเดิม)
STEP_LABELS = {
    "visit": "เข้าเว็บ",
    "start": "เริ่มทำ Quiz",
    "answered": "ตอบ Quiz",
    "complete": "ทำ Quiz เสร็จ",
    "lead": "ฝากข้อมูล",
}

st.set_page_config(page_title="Ads Dashboard", page_icon="📊", layout="wide")


# ---------------- โหลดข้อมูล ----------------
@st.cache_data(ttl=900)  # cache 15 นาที
def load_data() -> pd.DataFrame:
    sa = _secret("gcp_service_account")
    if sa:
        # แบบปลอดภัย: ใช้ service account (ชีตไม่ต้องเปิดสาธารณะ)
        import gspread

        gc = gspread.service_account_from_dict(dict(sa))
        rows = gc.open_by_key(REPORT_SHEET_ID).worksheet(TAB).get_all_values()
        df = pd.DataFrame(rows[1:], columns=rows[0])
    else:
        # แบบง่าย: ชีตต้องแชร์ "ทุกคนที่มีลิงก์ดูได้"
        url = (f"https://docs.google.com/spreadsheets/d/{REPORT_SHEET_ID}"
               f"/gviz/tq?tqx=out:csv&sheet={quote(TAB)}")
        df = pd.read_csv(url, dtype=str)

    df.columns = [c.strip() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    num_cols = ["spend", "impressions", "link_clicks"] + [c for c in df.columns if c.startswith("n_")]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
    for c in ["campaign_name", "ad_name"]:
        df[c] = df[c].fillna("").replace("", "(ไม่ทราบชื่อ)")
    return df


def thb(x):
    return f"฿{x:,.0f}"


def safe_div(a, b):
    return a / b if b else None


try:
    df = load_data()
except Exception as e:  # noqa: BLE001
    st.error(f"โหลดข้อมูลไม่ได้: {e}")
    st.info("เช็กว่าใส่ REPORT_SHEET_ID ถูกต้อง และชีตแชร์แบบ 'ทุกคนที่มีลิงก์ดูได้' "
            "หรือตั้งค่า service account ใน secrets แล้ว")
    st.stop()

if df.empty:
    st.warning("ยังไม่มีข้อมูลในแท็บ Ads_x_Funnel")
    st.stop()

step_cols = [c for c in df.columns if c.startswith("n_")]          # เรียงตามที่ script จัดไว้
step_names = {c: STEP_LABELS.get(c[2:], c[2:]) for c in step_cols}
last_step = step_cols[-1] if step_cols else None

# ---------------- ตัวกรอง (sidebar) ----------------
if st.sidebar.button("🔄 ดึงข้อมูลล่าสุด", width="stretch"):
    load_data.clear()
    st.rerun()
st.sidebar.caption(f"ข้อมูลถึงวันที่ {df['date'].max():%d/%m/%Y} · รีเฟรชอัตโนมัติทุก 15 นาที")
st.sidebar.header("ตัวกรอง")
view = st.sidebar.radio("ดูแบบ", ["รายวัน", "รายเดือน"], horizontal=True)

min_d, max_d = df["date"].min().date(), df["date"].max().date()
# รายวัน: เริ่มที่ 30 วันล่าสุด / รายเดือน: เริ่มที่ข้อมูลทั้งหมด
default_start = min_d if view == "รายเดือน" else max(min_d, max_d - timedelta(days=29))
picked = st.sidebar.date_input("ช่วงวันที่", (default_start, max_d), min_value=min_d,
                               max_value=max_d, key=f"range_{view}")
start_d, end_d = (picked if isinstance(picked, (list, tuple)) and len(picked) == 2 else (min_d, max_d))

campaigns = sorted(df["campaign_name"].unique())
sel_camp = st.sidebar.multiselect("แคมเปญ", campaigns, placeholder="ทุกแคมเปญ")

mask = (df["date"].dt.date >= start_d) & (df["date"].dt.date <= end_d)
if sel_camp:
    mask &= df["campaign_name"].isin(sel_camp)
cur = df[mask]

# ช่วงก่อนหน้า (ความยาวเท่ากัน) ไว้เทียบ
span = (end_d - start_d).days + 1
prev_mask = (df["date"].dt.date >= start_d - timedelta(days=span)) & (df["date"].dt.date < start_d)
if sel_camp:
    prev_mask &= df["campaign_name"].isin(sel_camp)
prev = df[prev_mask]

# ---------------- หัวข้อ ----------------
st.title("📊 ผลโฆษณา Meta → เว็บไซต์")
st.caption(f"ข้อมูล {start_d:%d/%m/%Y} – {end_d:%d/%m/%Y}  ·  เทียบกับ {span} วันก่อนหน้า")


# ---------------- KPI ----------------
def delta(cur_v, prev_v, invert=False):
    if not prev_v:
        return None
    pct = round((cur_v - prev_v) / prev_v * 100)
    return f"{pct:+d}%" if pct else "0%"


kpis = [("💰 ใช้เงิน", "spend", True), ("👆 คนกดแอด", "link_clicks", False)]
kpis += [(f"🌐 {step_names[c]}" if i == 0 else f"🎯 {step_names[c]}", c, False) for i, c in enumerate(step_cols)]
cols = st.columns(len(kpis) + 1)
for col, (label, field, money) in zip(cols, kpis):
    v, pv = cur[field].sum(), prev[field].sum()
    col.metric(label, thb(v) if money else f"{v:,.0f} คน", delta(v, pv),
               delta_color="off" if money else "normal")

if last_step:
    cpa = safe_div(cur["spend"].sum(), cur[last_step].sum())
    pcpa = safe_div(prev["spend"].sum(), prev[last_step].sum())
    cols[-1].metric(f"🏷️ ต้นทุน/คน ({step_names[last_step]})",
                    thb(cpa) if cpa else "-",
                    delta(cpa, pcpa) if cpa and pcpa else None,
                    delta_color="inverse")

st.divider()

# ---------------- รวมตามวัน / เดือน ----------------
period = cur["date"].dt.to_period("M").dt.to_timestamp() if view == "รายเดือน" else cur["date"]
agg = (cur.assign(period=period)
          .groupby("period")[["spend", "link_clicks"] + step_cols].sum()
          .sort_index())

# กราฟ: แท่ง = เงิน, เส้น = คนแต่ละ step
fig = go.Figure()
fig.add_bar(x=agg.index, y=agg["spend"], name="ใช้เงิน (บาท)", marker_color="#B8C4D6", yaxis="y")
palette = ["#2563EB", "#16A34A", "#EA580C", "#9333EA", "#DC2626"]
fig.add_scatter(x=agg.index, y=agg["link_clicks"], name="คนกดแอด", mode="lines+markers",
                line=dict(color="#64748B", dash="dot"), yaxis="y2")
for i, c in enumerate(step_cols):
    fig.add_scatter(x=agg.index, y=agg[c], name=step_names[c], mode="lines+markers",
                    line=dict(color=palette[i % len(palette)], width=3), yaxis="y2")
fig.update_layout(
    title=f"ใช้เงินเท่าไร ได้ผลแค่ไหน ({view})",
    yaxis=dict(title="บาท", showgrid=False, rangemode="tozero"),
    yaxis2=dict(title="คน", overlaying="y", side="right", rangemode="tozero"),
    legend=dict(orientation="h", y=-0.2), height=420, margin=dict(t=60, b=10),
    hovermode="x unified",
)
if view == "รายเดือน":
    fig.update_xaxes(tickformat="%b %Y", dtick="M1")
st.plotly_chart(fig, width="stretch")

# ตาราง
tbl = agg.copy()
if last_step:
    tbl["ต้นทุน/คน"] = tbl["spend"] / tbl[last_step].replace(0, pd.NA)
tbl = tbl.sort_index(ascending=False)                       # ใหม่ -> เก่า (เรียงก่อนแปลงเป็นข้อความ)
tbl.index = tbl.index.strftime("%b %Y" if view == "รายเดือน" else "%d/%m/%Y")
tbl = tbl.rename(columns={"spend": "ใช้เงิน", "link_clicks": "คนกดแอด", **step_names})
tbl.index.name = "เดือน" if view == "รายเดือน" else "วันที่"

st.subheader(f"ตาราง{view}")
fmt = {c: "{:,.0f}" for c in tbl.columns}
fmt["ใช้เงิน"] = "฿{:,.0f}"
if "ต้นทุน/คน" in tbl:
    fmt["ต้นทุน/คน"] = lambda v: "-" if pd.isna(v) else f"฿{v:,.0f}"
st.dataframe(tbl.style.format(fmt), width="stretch")

st.divider()

# ---------------- รายแอด + funnel ----------------
left, right = st.container(), st.container()

with left:
    st.subheader("แอดไหนคุ้มที่สุด")
    by_ad = cur.groupby(["campaign_name", "ad_name"])[["spend", "link_clicks"] + step_cols].sum()
    if last_step:
        by_ad["ต้นทุน/คน"] = by_ad["spend"] / by_ad[last_step].replace(0, pd.NA)
        by_ad = by_ad.sort_values("ต้นทุน/คน", na_position="last")
    by_ad = by_ad.reset_index().rename(columns={
        "campaign_name": "แคมเปญ", "ad_name": "แอด", "spend": "ใช้เงิน",
        "link_clicks": "คนกดแอด", **step_names})
    fmt_ad = {c: "{:,.0f}" for c in by_ad.columns if c not in ("แคมเปญ", "แอด")}
    fmt_ad["ใช้เงิน"] = "฿{:,.0f}"
    if "ต้นทุน/คน" in by_ad:
        fmt_ad["ต้นทุน/คน"] = lambda v: "-" if pd.isna(v) else f"฿{v:,.0f}"
    styled = by_ad.style.format(fmt_ad)
    if "ต้นทุน/คน" in by_ad and by_ad["ต้นทุน/คน"].notna().any():
        styled = styled.background_gradient(subset=["ต้นทุน/คน"], cmap="RdYlGn_r")
    st.dataframe(styled, width="stretch", hide_index=True)

with right:
    st.subheader("คนหายไปตรงไหน")
    stages = ["คนกดแอด"] + [step_names[c] for c in step_cols]
    values = [cur["link_clicks"].sum()] + [cur[c].sum() for c in step_cols]
    ffig = go.Figure(go.Funnel(y=stages, x=values, textinfo="value+percent initial",
                               marker=dict(color=["#64748B"] + palette[:len(step_cols)])))
    ffig.update_layout(height=320, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(ffig, width="stretch")

st.caption("ข้อมูลอัปเดตทุกวันจาก Meta Ads และ funnel บนเว็บ · นับคนไม่ซ้ำต่อวัน "
           "· 'คนกดแอด' = link clicks จาก Meta")
