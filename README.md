# FC Balance App — Sahamit Products Co., Ltd.
## วิธีรัน

```bash
# 1. ติดตั้ง dependencies
pip install -r requirements.txt

# 2. รันแอป
python main.py
```

เปิด Browser ที่ http://127.0.0.1:5050 อัตโนมัติ

## Screens ที่มี
- 📈 Dashboard — KPI Overview + FC Balance + Pipeline
- 📥 FC Import — นำเข้าไฟล์ Forecast
- ⚖️ FC Balance — Pivot Table ทุก Item × Month
- 🛒 Phases Order — RM/PKG Purchase Orders
- 🏭 Production Plan — OEM Schedule + Gantt
- 📋 Sale-in Order — CJ Express Orders
- 📊 Reports — FC vs Order vs Production
- 📦 Item Master — สินค้า + Lead Time

## Phase ถัดไป
- เชื่อมต่อ Microsoft Dataverse (MSAL Authentication)
- Supplier Portal (FastAPI + Web)
