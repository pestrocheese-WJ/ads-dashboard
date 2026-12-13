# Ads Dashboard (Streamlit)

ใช้ข้อมูลจากแท็บ `Ads_x_Funnel` ใน **ชีตรายงานใหม่** (ชีตที่ Apps Script เขียนผลลงทุกวัน)

## รันในเครื่อง

```bash
pip install -r requirements.txt
streamlit run app.py
```

## เชื่อมกับชีต (เลือก 1 แบบ)

สร้างไฟล์ `.streamlit/secrets.toml` ไว้ข้าง `app.py`

### แบบ A: ง่าย (ชีตต้องแชร์แบบ "ทุกคนที่มีลิงก์ดูได้")

```toml
REPORT_SHEET_ID = "ID ของชีตรายงาน"
```

> ใครมีลิงก์ชีตก็เห็นข้อมูล spend ได้ ถ้าไม่ต้องการ ใช้แบบ B

### แบบ B: ปลอดภัย (service account, ชีตไม่ต้องเปิดสาธารณะ)

1. Google Cloud Console → สร้างโปรเจกต์ → เปิด **Google Sheets API**
2. IAM & Admin → Service Accounts → Create → Keys → Add key → JSON (ดาวน์โหลดไฟล์)
3. แชร์ชีตรายงานให้อีเมล service account (xxx@xxx.iam.gserviceaccount.com) สิทธิ์ **Viewer**
4. ใส่ใน secrets.toml:

```toml
REPORT_SHEET_ID = "ID ของชีตรายงาน"

[gcp_service_account]
type = "service_account"
project_id = "..."
private_key_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
client_email = "...@....iam.gserviceaccount.com"
client_id = "..."
token_uri = "https://oauth2.googleapis.com/token"
```

(คัดลอกค่าจากไฟล์ JSON ที่ดาวน์โหลดมา)

## ให้ผู้บริหารเปิดดูได้ (ฟรี)

1. อัปโหลด `app.py` + `requirements.txt` ขึ้น GitHub repo (**ห้ามอัป secrets.toml**)
2. share.streamlit.io → New app → เลือก repo → Advanced settings → วางเนื้อหา secrets.toml ลงช่อง Secrets
3. Deploy แล้วส่งลิงก์ให้ผู้บริหาร
4. ถ้าไม่อยากให้คนอื่นเห็น: Settings → Sharing → เลือก "Only specific people" แล้วใส่อีเมลผู้บริหาร

ข้อมูลใน dashboard จะ cache 15 นาที และอัปเดตตามชีตที่ Apps Script รันทุกเช้า

## เปลี่ยนชื่อ step ภาษาไทย

แก้ `STEP_LABELS` ใน `app.py` เช่น `"lead": "ฝากข้อมูล"` (step ใหม่จากเว็บจะขึ้นเองอัตโนมัติ)
