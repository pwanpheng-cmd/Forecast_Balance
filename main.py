"""
FC Balance Management System
Sahamit Products Co., Ltd. — Supply Chain Division
Run: python main.py
"""

from flask import Flask, jsonify, render_template_string
import webbrowser, threading, json
from datetime import datetime

app = Flask(__name__)

# ─────────────────────────────────────────────
#  MOCK DATA  (Phase 1: replace with Dataverse)
# ─────────────────────────────────────────────
ITEMS = [
    {"code":"SHM-0001","name":"น้ำปลา 700ml","cat":"Condiment","uom":"BTL","pc_ctn":12,"supplier":"SUP-001","lt_fg":30,"lt_rm":60,"lt_pkg":45,"total_lt":135,"active":True},
    {"code":"SHM-0002","name":"น้ำปลา 300ml","cat":"Condiment","uom":"BTL","pc_ctn":24,"supplier":"SUP-001","lt_fg":30,"lt_rm":60,"lt_pkg":45,"total_lt":135,"active":True},
    {"code":"SHM-0003","name":"ซอสพริก 250ml","cat":"Sauce","uom":"BTL","pc_ctn":24,"supplier":"SUP-002","lt_fg":25,"lt_rm":50,"lt_pkg":40,"total_lt":115,"active":True},
    {"code":"SHM-0004","name":"น้ำมันพืช 1L","cat":"Oil","uom":"BTL","pc_ctn":12,"supplier":"SUP-003","lt_fg":20,"lt_rm":90,"lt_pkg":30,"total_lt":140,"active":True},
    {"code":"SHM-0005","name":"ข้าวสาร 5kg","cat":"Grain","uom":"BAG","pc_ctn":4,"supplier":"SUP-004","lt_fg":15,"lt_rm":45,"lt_pkg":20,"total_lt":80,"active":True},
    {"code":"SHM-0006","name":"ซีอิ๊วขาว 700ml","cat":"Condiment","uom":"BTL","pc_ctn":12,"supplier":"SUP-001","lt_fg":30,"lt_rm":60,"lt_pkg":45,"total_lt":135,"active":True},
]

FC_HISTORY = [
    {"id":"FC00001","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0001","revision":"Original","month":"Oct","year":2025,"fc_qty":15000,"prev":0,"delta":15000,"delta_type":"ADD","by":"System"},
    {"id":"FC00002","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0001","revision":"Original","month":"Nov","year":2025,"fc_qty":18000,"prev":0,"delta":18000,"delta_type":"ADD","by":"System"},
    {"id":"FC00003","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0001","revision":"Original","month":"Dec","year":2025,"fc_qty":16500,"prev":0,"delta":16500,"delta_type":"ADD","by":"System"},
    {"id":"FC00004","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0001","revision":"Original","month":"Jan","year":2026,"fc_qty":14000,"prev":0,"delta":14000,"delta_type":"ADD","by":"System"},
    {"id":"FC00005","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0002","revision":"Original","month":"Oct","year":2025,"fc_qty":13000,"prev":0,"delta":13000,"delta_type":"ADD","by":"System"},
    {"id":"FC00006","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0002","revision":"Original","month":"Nov","year":2025,"fc_qty":15000,"prev":0,"delta":15000,"delta_type":"ADD","by":"System"},
    {"id":"FC00007","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0002","revision":"Original","month":"Dec","year":2025,"fc_qty":12000,"prev":0,"delta":12000,"delta_type":"ADD","by":"System"},
    {"id":"FC00008","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0002","revision":"Original","month":"Jan","year":2026,"fc_qty":11000,"prev":0,"delta":11000,"delta_type":"ADD","by":"System"},
    {"id":"FC00009","load_date":"15/11/2025","source":"Forecast_Revised_Nov25.xlsx","item":"SHM-0002","revision":"Rev1","month":"Nov","year":2025,"fc_qty":17000,"prev":15000,"delta":2000,"delta_type":"REVISE","by":"โอ๋"},
    {"id":"FC00010","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0003","revision":"Original","month":"Oct","year":2025,"fc_qty":8000,"prev":0,"delta":8000,"delta_type":"ADD","by":"System"},
    {"id":"FC00011","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0003","revision":"Original","month":"Nov","year":2025,"fc_qty":9500,"prev":0,"delta":9500,"delta_type":"ADD","by":"System"},
    {"id":"FC00012","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0004","revision":"Original","month":"Oct","year":2025,"fc_qty":22000,"prev":0,"delta":22000,"delta_type":"ADD","by":"System"},
    {"id":"FC00013","load_date":"01/10/2025","source":"Forecast_Oct25-Jan26.xlsx","item":"SHM-0004","revision":"Original","month":"Nov","year":2025,"fc_qty":25000,"prev":0,"delta":25000,"delta_type":"ADD","by":"System"},
]

PHASES_ORDERS = [
    {"id":"PH-0001","order_date":"01/10/2025","exp_delivery":"05/11/2025","act_delivery":"05/11/2025","supplier":"SUP-001","item":"RM-0101","item_name":"น้ำปลาดิบ","type":"RM","uom":"L","order_qty":80000,"received_qty":80000,"fc_ref":"Oct-25","unit_cost":12.5,"status":"Received"},
    {"id":"PH-0002","order_date":"01/10/2025","exp_delivery":"05/11/2025","act_delivery":"05/11/2025","supplier":"SUP-001","item":"RM-0102","item_name":"เกลือ","type":"RM","uom":"KG","order_qty":5000,"received_qty":5000,"fc_ref":"Oct-25","unit_cost":3.2,"status":"Received"},
    {"id":"PH-0003","order_date":"15/10/2025","exp_delivery":"20/11/2025","act_delivery":None,"supplier":"SUP-002","item":"PKG-0201","item_name":"ขวด PET 700ml","type":"PKG","uom":"PCS","order_qty":50000,"received_qty":30000,"fc_ref":"Nov-25","unit_cost":4.8,"status":"Partial"},
    {"id":"PH-0004","order_date":"01/11/2025","exp_delivery":"10/12/2025","act_delivery":None,"supplier":"SUP-001","item":"RM-0101","item_name":"น้ำปลาดิบ","type":"RM","uom":"L","order_qty":95000,"received_qty":0,"fc_ref":"Nov-25","unit_cost":12.5,"status":"Confirmed"},
    {"id":"PH-0005","order_date":"15/11/2025","exp_delivery":"25/12/2025","act_delivery":None,"supplier":"SUP-003","item":"RM-0301","item_name":"น้ำมันปาล์ม","type":"RM","uom":"L","order_qty":45000,"received_qty":0,"fc_ref":"Dec-25","unit_cost":28.0,"status":"Draft"},
    {"id":"PH-0006","order_date":"20/11/2025","exp_delivery":"05/01/2026","act_delivery":None,"supplier":"SUP-002","item":"PKG-0202","item_name":"ขวด PET 300ml","type":"PKG","uom":"PCS","order_qty":60000,"received_qty":0,"fc_ref":"Dec-25","unit_cost":3.2,"status":"Draft"},
]

PRODUCTION_PLANS = [
    {"id":"PP-0001","plan_date":"01/10/2025","item":"SHM-0001","item_name":"น้ำปลา 700ml","fc_ref":"Oct-25","plan_qty":16000,"actual_qty":16000,"start":"05/10/2025","end":"20/10/2025","act_end":"20/10/2025","rm_ready":True,"pkg_ready":True,"batch":"BAT-2025-101","supplier":"SUP-001","status":"Completed"},
    {"id":"PP-0002","plan_date":"01/10/2025","item":"SHM-0002","item_name":"น้ำปลา 300ml","fc_ref":"Oct-25","plan_qty":13000,"actual_qty":13000,"start":"05/10/2025","end":"22/10/2025","act_end":"22/10/2025","rm_ready":True,"pkg_ready":True,"batch":"BAT-2025-102","supplier":"SUP-001","status":"Completed"},
    {"id":"PP-0003","plan_date":"15/10/2025","item":"SHM-0001","item_name":"น้ำปลา 700ml","fc_ref":"Nov-25","plan_qty":18000,"actual_qty":12000,"start":"01/11/2025","end":"18/11/2025","act_end":None,"rm_ready":True,"pkg_ready":False,"batch":"BAT-2025-111","supplier":"SUP-001","status":"In_Process"},
    {"id":"PP-0004","plan_date":"15/10/2025","item":"SHM-0002","item_name":"น้ำปลา 300ml","fc_ref":"Nov-25","plan_qty":17000,"actual_qty":0,"start":"10/11/2025","end":"25/11/2025","act_end":None,"rm_ready":True,"pkg_ready":False,"batch":"BAT-2025-112","supplier":"SUP-001","status":"Planned"},
    {"id":"PP-0005","plan_date":"01/11/2025","item":"SHM-0003","item_name":"ซอสพริก 250ml","fc_ref":"Nov-25","plan_qty":9500,"actual_qty":0,"start":"15/11/2025","end":"28/11/2025","act_end":None,"rm_ready":False,"pkg_ready":False,"batch":None,"supplier":"SUP-002","status":"Planned"},
    {"id":"PP-0006","plan_date":"10/11/2025","item":"SHM-0004","item_name":"น้ำมันพืช 1L","fc_ref":"Nov-25","plan_qty":25000,"actual_qty":0,"start":"20/12/2025","end":"10/01/2026","act_end":None,"rm_ready":False,"pkg_ready":False,"batch":None,"supplier":"SUP-003","status":"Planned"},
]

SALEIN_ORDERS = [
    {"id":"SO-0001","po_date":"01/11/2025","delivery":"20/11/2025","po_no":"CJ-PO-8801","shm_item":"SHM-0001","cj_item":"CJ-10001","desc":"น้ำปลา 700ml","uom":"BTL","order_qty":3000,"actual_qty":3000,"price":85,"del_month":"Nov-25","fc_ref":"Nov-25","status":"✔️ Done","otif":True},
    {"id":"SO-0002","po_date":"01/11/2025","delivery":"20/11/2025","po_no":"CJ-PO-8801","shm_item":"SHM-0002","cj_item":"CJ-10002","desc":"น้ำปลา 300ml","uom":"BTL","order_qty":2000,"actual_qty":2000,"price":42,"del_month":"Nov-25","fc_ref":"Nov-25","status":"✔️ Done","otif":True},
    {"id":"SO-0003","po_date":"10/11/2025","delivery":"30/11/2025","po_no":"CJ-PO-8815","shm_item":"SHM-0001","cj_item":"CJ-10001","desc":"น้ำปลา 700ml","uom":"BTL","order_qty":5000,"actual_qty":None,"price":85,"del_month":"Nov-25","fc_ref":"Nov-25","status":"📦 Booking","otif":None},
    {"id":"SO-0004","po_date":"10/11/2025","delivery":"30/11/2025","po_no":"CJ-PO-8815","shm_item":"SHM-0003","cj_item":"CJ-10005","desc":"ซอสพริก 250ml","uom":"BTL","order_qty":2500,"actual_qty":None,"price":55,"del_month":"Nov-25","fc_ref":"Nov-25","status":"✅ Confirm","otif":None},
    {"id":"SO-0005","po_date":"20/11/2025","delivery":"15/12/2025","po_no":"CJ-PO-8830","shm_item":"SHM-0004","cj_item":"CJ-10008","desc":"น้ำมันพืช 1L","uom":"BTL","order_qty":8000,"actual_qty":None,"price":62,"del_month":"Dec-25","fc_ref":"Dec-25","status":"🆕 New PO","otif":None},
    {"id":"SO-0006","po_date":"20/11/2025","delivery":"15/12/2025","po_no":"CJ-PO-8830","shm_item":"SHM-0001","cj_item":"CJ-10001","desc":"น้ำปลา 700ml","uom":"BTL","order_qty":6000,"actual_qty":None,"price":85,"del_month":"Dec-25","fc_ref":"Dec-25","status":"🆕 New PO","otif":None},
]

# ─── API Endpoints ───────────────────────────────────────────────────────────
@app.route("/api/items")
def api_items(): return jsonify(ITEMS)

@app.route("/api/fc_history")
def api_fc_history(): return jsonify(FC_HISTORY)

@app.route("/api/phases_orders")
def api_phases_orders(): return jsonify(PHASES_ORDERS)

@app.route("/api/production_plans")
def api_production_plans(): return jsonify(PRODUCTION_PLANS)

@app.route("/api/salein_orders")
def api_salein_orders(): return jsonify(SALEIN_ORDERS)

@app.route("/api/kpi")
def api_kpi():
    # Compute FC Balance per item
    balance = {}
    for h in FC_HISTORY:
        key = (h["item"], h["month"], h["year"])
        balance[key] = balance.get(key, 0) + h["delta"]
    total_fc = sum(balance.values())
    active_items = len(set(h["item"] for h in FC_HISTORY))
    # Coverage: salein done / fc balance
    done_qty = sum(s["actual_qty"] or 0 for s in SALEIN_ORDERS if s["status"] == "✔️ Done")
    coverage = round((done_qty / total_fc * 100) if total_fc else 0, 1)
    open_fc_items = len([i for i in ITEMS if not any(
        h["item"] == i["code"] and (h["month"] in ["Nov","Dec"] or h["year"] == 2026)
        for h in FC_HISTORY
    )])
    return jsonify({
        "total_fc": total_fc,
        "coverage_pct": coverage,
        "active_items": active_items,
        "open_fc_items": open_fc_items,
        "otif_pct": 100,
        "pending_po": len([p for p in PHASES_ORDERS if p["status"] in ["Draft","Confirmed"]]),
    })

@app.route("/")
def index():
    return render_template_string(HTML_APP)

# ─────────────────────────────────────────────────────────────────────────────
#  FULL HTML APP  (Single Page Application)
# ─────────────────────────────────────────────────────────────────────────────
HTML_APP = r"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FC Balance — Sahamit Products</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#080d1a;--sidebar:#0d1424;--card:#0f1829;--card2:#111c32;
  --border:#1e2d4a;--text:#e2e8f0;--muted:#64748b;--faint:#4a6fa5;
  --blue:#3b82f6;--green:#22d3a5;--yellow:#f59e0b;--red:#f43f5e;--purple:#a78bfa;
  --accent-blue:#2563eb;--accent-purple:#7c3aed;
}
html,body{height:100%;background:var(--bg);color:var(--text);font-family:'IBM Plex Sans Thai',sans-serif;font-size:13px;overflow:hidden}
.app{display:flex;height:100vh}

/* SIDEBAR */
.sidebar{width:220px;background:var(--sidebar);border-right:1px solid var(--border);display:flex;flex-direction:column;flex-shrink:0;transition:width .2s}
.logo{padding:20px 18px 14px;border-bottom:1px solid var(--border)}
.logo-sub{font-size:10px;color:var(--faint);letter-spacing:3px;font-weight:700;margin-bottom:4px}
.logo-main{font-size:15px;font-weight:700;color:var(--text)}
.logo-ver{font-size:10px;color:var(--faint);margin-top:2px}
.nav{flex:1;padding:10px 0}
.nav-item{display:flex;align-items:center;gap:10px;padding:9px 18px;cursor:pointer;
  border-left:3px solid transparent;color:var(--muted);font-size:12.5px;transition:all .15s;white-space:nowrap}
.nav-item:hover{color:var(--text);background:#ffffff06}
.nav-item.active{color:#93c5fd;background:linear-gradient(90deg,#1a3a6b22,transparent);border-left-color:var(--blue);font-weight:600}
.nav-icon{font-size:14px;width:18px;flex-shrink:0}
.user-area{padding:14px 18px;border-top:1px solid var(--border)}
.user-avatar{width:30px;height:30px;border-radius:50%;background:linear-gradient(135deg,var(--accent-blue),var(--accent-purple));
  display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#fff;flex-shrink:0}
.user-info{font-size:11.5px;font-weight:600;color:#cbd5e1}
.user-role{font-size:10px;color:var(--faint)}

/* MAIN */
.main{flex:1;overflow:hidden;display:flex;flex-direction:column}
.topbar{padding:14px 24px;background:var(--sidebar);border-bottom:1px solid var(--border);
  display:flex;align-items:center;justify-content:space-between;flex-shrink:0}
.topbar-title{font-size:18px;font-weight:700;color:#f1f5f9}
.topbar-sub{font-size:11px;color:var(--faint);margin-top:2px}
.btn{padding:6px 14px;border-radius:6px;border:none;cursor:pointer;font-size:11.5px;font-family:inherit;transition:all .15s}
.btn-ghost{border:1px solid var(--border);background:transparent;color:var(--muted)}
.btn-ghost:hover{color:var(--text);border-color:var(--faint)}
.btn-primary{background:linear-gradient(135deg,var(--accent-blue),var(--accent-purple));color:#fff;font-weight:600}
.btn-primary:hover{opacity:.9}
.btn-success{background:#166534;color:#4ade80;border:1px solid #166534}
.btn-warn{background:#78350f22;color:var(--yellow);border:1px solid #78350f}
.btn-danger{background:#7f1d1d22;color:var(--red);border:1px solid #7f1d1d}
.content{flex:1;overflow-y:auto;padding:20px 24px;display:flex;flex-direction:column;gap:18px}

/* CARDS */
.card{background:var(--card);border:1px solid var(--border);border-radius:10px;overflow:hidden}
.card-header{padding:12px 18px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between}
.card-title{font-size:13px;font-weight:700;color:var(--text)}
.card-sub{font-size:10.5px;color:var(--faint);margin-left:8px}
.card-body{padding:16px 18px}

/* KPI GRID */
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.kpi-card{background:var(--card);border-radius:10px;padding:16px 18px;
  border:1px solid transparent;border-top-width:3px;position:relative;overflow:hidden}
.kpi-label{font-size:10px;color:var(--muted);letter-spacing:1px;text-transform:uppercase;margin-bottom:8px}
.kpi-val{font-size:26px;font-weight:800;letter-spacing:-1px;color:#f1f5f9;line-height:1}
.kpi-unit{font-size:11px;color:var(--muted);margin-left:4px}
.kpi-delta{font-size:10.5px;margin-top:5px}

/* TABLES */
.tbl-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:12px}
th{padding:9px 14px;text-align:left;color:var(--faint);font-weight:600;font-size:10.5px;
   letter-spacing:.5px;background:#091120;border-bottom:1px solid var(--border)}
td{padding:9px 14px;border-bottom:1px solid #1a2540;color:#cbd5e1}
tr:hover td{background:#131e35}
tr:last-child td{border-bottom:none}
td.num{text-align:right;font-family:'IBM Plex Mono',monospace;font-size:11.5px}
td.center{text-align:center}

/* BADGES */
.badge{display:inline-block;padding:2px 9px;border-radius:20px;font-size:10px;font-weight:600}
.badge-ok{background:#166534;color:#4ade80}
.badge-warn{background:#78350f;color:#fbbf24}
.badge-danger{background:#7f1d1d;color:#fca5a5}
.badge-blue{background:#1e3a5f;color:#93c5fd}
.badge-purple{background:#3b1f6e;color:#c4b5fd}
.badge-gray{background:#1e293b;color:#94a3b8}

/* PROGRESS */
.cov-bar-wrap{display:flex;align-items:center;gap:8px;min-width:120px}
.cov-track{flex:1;height:5px;background:#1e2535;border-radius:4px;overflow:hidden}
.cov-fill{height:100%;border-radius:4px;transition:width .8s}
.cov-pct{font-size:10.5px;font-weight:700;min-width:30px;text-align:right}

/* PIPELINE */
.pipe-wrap{display:flex;height:12px;border-radius:3px;overflow:hidden;gap:1px}
.pipe-seg{height:100%}

/* ALERTS */
.alert-item{padding:10px 14px;border-left:3px solid;border-radius:0 6px 6px 0;margin:4px 0;cursor:pointer;transition:opacity .15s}
.alert-item:hover{opacity:.8}
.alert-msg{font-size:11.5px;color:#cbd5e1;line-height:1.5}
.alert-time{font-size:10px;color:var(--faint);margin-top:3px}

/* FORM */
.form-group{display:flex;flex-direction:column;gap:5px;margin-bottom:14px}
.form-label{font-size:11px;color:var(--faint);font-weight:600;letter-spacing:.5px}
.form-input{background:#091120;border:1px solid var(--border);border-radius:6px;
  padding:8px 12px;color:var(--text);font-size:12px;font-family:inherit;outline:none}
.form-input:focus{border-color:var(--blue)}
.form-select{background:#091120;border:1px solid var(--border);border-radius:6px;
  padding:8px 12px;color:var(--text);font-size:12px;font-family:inherit;outline:none}

/* DROP ZONE */
.dropzone{border:2px dashed var(--border);border-radius:12px;padding:40px;text-align:center;
  cursor:pointer;transition:all .2s;background:#091120}
.dropzone:hover,.dropzone.drag{border-color:var(--blue);background:#1e3a6b22}
.dropzone-icon{font-size:36px;margin-bottom:12px}
.dropzone-text{font-size:13px;color:var(--muted)}
.dropzone-sub{font-size:11px;color:var(--faint);margin-top:4px}

/* REPORT BARS */
.rpt-bar{display:flex;align-items:center;gap:12px;margin-bottom:6px}
.rpt-label{font-size:11px;color:var(--muted);min-width:110px}
.rpt-track{flex:1;height:18px;background:#1e2535;border-radius:3px;overflow:hidden;position:relative}
.rpt-fill{height:100%;position:absolute;left:0;top:0;transition:width .8s}
.rpt-num{font-size:10.5px;font-family:'IBM Plex Mono',monospace;min-width:70px;text-align:right;color:#cbd5e1}

/* STATUS DOT */
.dot{width:7px;height:7px;border-radius:50%;display:inline-block;margin-right:5px;flex-shrink:0}

/* SCROLLBAR */
::-webkit-scrollbar{width:5px;height:5px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#1e2d4a;border-radius:10px}

/* ANIMATIONS */
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.screen{animation:fadeIn .2s ease}

/* GRID HELPERS */
.row{display:flex;gap:16px}
.col{flex:1}
.col-fixed{flex-shrink:0}
</style>
</head>
<body>
<div class="app">

<!-- ── SIDEBAR ── -->
<div class="sidebar">
  <div class="logo">
    <div class="logo-sub">SAHAMIT PRODUCTS</div>
    <div class="logo-main">FC Balance</div>
    <div class="logo-ver">v1.0 · Supply Chain</div>
  </div>
  <nav class="nav" id="nav">
    <div class="nav-item active" onclick="go('dashboard')"><span class="nav-icon">📈</span>Dashboard</div>
    <div class="nav-item" onclick="go('fc_import')"><span class="nav-icon">📥</span>FC Import</div>
    <div class="nav-item" onclick="go('fc_balance')"><span class="nav-icon">⚖️</span>FC Balance</div>
    <div class="nav-item" onclick="go('phases_order')"><span class="nav-icon">🛒</span>Phases Order</div>
    <div class="nav-item" onclick="go('production')"><span class="nav-icon">🏭</span>Production Plan</div>
    <div class="nav-item" onclick="go('salein')"><span class="nav-icon">📋</span>Sale-in Order</div>
    <div class="nav-item" onclick="go('report')"><span class="nav-icon">📊</span>Reports</div>
    <div class="nav-item" onclick="go('items')"><span class="nav-icon">📦</span>Item Master</div>
  </nav>
  <div class="user-area">
    <div style="display:flex;align-items:center;gap:10px">
      <div class="user-avatar">โอ๋</div>
      <div>
        <div class="user-info">Phetrung R.</div>
        <div class="user-role">Deputy Director SC</div>
      </div>
    </div>
  </div>
</div>

<!-- ── MAIN ── -->
<div class="main">
  <div class="topbar">
    <div>
      <div class="topbar-title" id="page-title">Dashboard — KPI Overview</div>
      <div class="topbar-sub" id="page-sub">Rolling 4M: Oct-25 — Jan-26 · อัปเดต: 28 Feb 2026</div>
    </div>
    <div style="display:flex;gap:8px" id="topbar-actions">
      <button class="btn btn-ghost" onclick="loadData()">⟳ Refresh</button>
      <button class="btn btn-primary" onclick="go('fc_import')">📥 Import FC</button>
    </div>
  </div>
  <div class="content" id="content">
    <div style="color:var(--muted);text-align:center;padding:60px">กำลังโหลด...</div>
  </div>
</div>
</div>

<script>
// ─── State ──────────────────────────────────────────────
let state = { screen: 'dashboard', data: {} };
const MONTHS = ['Oct','Nov','Dec','Jan'];
const MONTH_LABELS = ['Oct-25','Nov-25','Dec-25','Jan-26'];

// ─── Routing ────────────────────────────────────────────
function go(screen) {
  state.screen = screen;
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  const titles = {
    dashboard:   ['Dashboard — KPI Overview',     'Rolling 4M: Oct-25 — Jan-26 · อัปเดต: 28 Feb 2026'],
    fc_import:   ['FC Import',                    'นำเข้าข้อมูล Forecast จากไฟล์ Excel'],
    fc_balance:  ['FC Balance',                   'ยอด Forecast คงเหลือ (Delta Accumulation)'],
    phases_order:['Phases Order — RM/PKG PO',     'แผนสั่งซื้อวัตถุดิบและบรรจุภัณฑ์'],
    production:  ['Production Plan',              'แผนการผลิตและสถานะ OEM Supplier'],
    salein:      ['Sale-in Order — CJ Express',   'คำสั่งซื้อจาก CJ Express ทุกสาขา'],
    report:      ['Reports — FC vs Coverage',     'วิเคราะห์ Forecast vs Order vs Production'],
    items:       ['Item Master',                  'รายการสินค้า FG + Lead Time + Supplier'],
  };
  const t = titles[screen] || [screen, ''];
  document.getElementById('page-title').textContent = t[0];
  document.getElementById('page-sub').textContent = t[1];
  const nav = document.querySelectorAll('.nav-item');
  const idx = ['dashboard','fc_import','fc_balance','phases_order','production','salein','report','items'].indexOf(screen);
  if (idx >= 0) nav[idx].classList.add('active');
  render();
}

// ─── Data Fetch ──────────────────────────────────────────
async function loadData() {
  const [kpi, fc, phases, prod, salein, items] = await Promise.all([
    fetch('/api/kpi').then(r=>r.json()),
    fetch('/api/fc_history').then(r=>r.json()),
    fetch('/api/phases_orders').then(r=>r.json()),
    fetch('/api/production_plans').then(r=>r.json()),
    fetch('/api/salein_orders').then(r=>r.json()),
    fetch('/api/items').then(r=>r.json()),
  ]);
  state.data = { kpi, fc, phases, prod, salein, items };
  render();
}

// ─── Helpers ────────────────────────────────────────────
function fmt(n){ return n != null ? Number(n).toLocaleString() : '—' }
function pct(n){ return n != null ? n + '%' : '—' }

function statusBadge(s) {
  const map = {
    'Received':  ['badge-ok', '✔️ Received'],
    'Confirmed': ['badge-blue', '✅ Confirmed'],
    'Partial':   ['badge-warn', '⚡ Partial'],
    'Draft':     ['badge-gray', '📝 Draft'],
    'Closed':    ['badge-gray', '🔒 Closed'],
    'Completed': ['badge-ok', '✔️ Completed'],
    'In_Process':['badge-purple', '🏭 In Process'],
    'Planned':   ['badge-blue', '📋 Planned'],
    'On_Hold':   ['badge-warn', '⏸ On Hold'],
    '✔️ Done':  ['badge-ok', '✔️ Done'],
    '📦 Booking':['badge-purple','📦 Booking'],
    '✅ Confirm':['badge-blue', '✅ Confirm'],
    '🆕 New PO': ['badge-gray', '🆕 New PO'],
    'Original':  ['badge-ok', '✅ Original'],
    'Rev1':      ['badge-purple','🔄 Rev1'],
    'Rev2':      ['badge-warn', '🔄 Rev2'],
  };
  const [cls, label] = map[s] || ['badge-gray', s];
  return `<span class="badge ${cls}">${label}</span>`;
}

function covBar(pct, width=120) {
  const c = pct >= 80 ? '#22d3a5' : pct >= 50 ? '#f59e0b' : '#f43f5e';
  return `<div class="cov-bar-wrap" style="min-width:${width}px">
    <div class="cov-track"><div class="cov-fill" style="width:${Math.min(pct,100)}%;background:${c}"></div></div>
    <span class="cov-pct" style="color:${c}">${pct}%</span>
  </div>`;
}

function fcBalance(itemCode) {
  if (!state.data.fc) return {Oct:0,Nov:0,Dec:0,Jan:0};
  const bal = {};
  MONTHS.forEach(m => {
    bal[m] = state.data.fc
      .filter(h => h.item === itemCode && h.month === m)
      .reduce((s,h) => s + h.delta, 0);
  });
  return bal;
}

function pipeBar(delivered, confirmed, inProcess, rmOrder, open) {
  const total = delivered + confirmed + inProcess + rmOrder + open || 1;
  const segs = [
    {v:delivered, c:'#22d3a5', t:'Delivered'},
    {v:confirmed, c:'#60a5fa', t:'Confirmed'},
    {v:inProcess, c:'#a78bfa', t:'In Process'},
    {v:rmOrder,   c:'#f59e0b', t:'RM Order'},
    {v:open,      c:'#f43f5e', t:'Open FC'},
  ];
  return `<div class="pipe-wrap">${segs.map(s => s.v > 0 ?
    `<div class="pipe-seg" style="width:${s.v/total*100}%;background:${s.c}" title="${s.t}: ${fmt(s.v)}"></div>` : '').join('')}</div>`;
}

// ─── Screens ────────────────────────────────────────────

function screenDashboard() {
  const kpi = state.data.kpi || {};
  const items = state.data.items || [];
  const fc = state.data.fc || [];
  const phases = state.data.phases || [];
  const prod = state.data.prod || [];

  // FC Balance per item
  const itemsRows = items.slice(0,6).map(item => {
    const bal = fcBalance(item.code);
    const total = Object.values(bal).reduce((a,b)=>a+b,0);
    const done = (state.data.salein || [])
      .filter(s => s.shm_item === item.code && s.status === '✔️ Done')
      .reduce((s,o) => s + (o.actual_qty || 0), 0);
    const cov = total > 0 ? Math.round(done / total * 100) : 0;
    return {item, bal, total, cov};
  });

  // Pipeline per item
  const pipeRows = items.slice(0,4).map(item => {
    const bal = fcBalance(item.code);
    const totalFC = Object.values(bal).reduce((a,b)=>a+b,0);
    const delivered = (state.data.salein||[]).filter(s=>s.shm_item===item.code&&s.status==='✔️ Done').reduce((s,o)=>s+(o.actual_qty||0),0);
    const confirmed = (state.data.salein||[]).filter(s=>s.shm_item===item.code&&s.status==='✅ Confirm').reduce((s,o)=>s+(o.order_qty||0),0);
    const booking   = (state.data.salein||[]).filter(s=>s.shm_item===item.code&&s.status==='📦 Booking').reduce((s,o)=>s+(o.order_qty||0),0);
    const inProcess = prod.filter(p=>p.item===item.code&&p.status==='In_Process').reduce((s,p)=>s+(p.plan_qty||0),0);
    const rmOrder   = phases.filter(p=>p.status==='Confirmed').length * 1000;
    const open = Math.max(0, totalFC - delivered - confirmed - booking - inProcess);
    const supplyPct = totalFC > 0 ? Math.round((delivered+confirmed+booking+inProcess) / totalFC * 100) : 0;
    return {item, delivered, confirmed: confirmed+booking, inProcess, rmOrder: Math.min(rmOrder,totalFC*0.1), open, supplyPct};
  });

  const alerts = [
    {type:'danger', msg:'SHM-0004 น้ำมันพืช 1L — Open FC สูง Coverage ต่ำมาก', time:'5 min ago'},
    {type:'warn',   msg:'SHM-0003 ซอสพริก — Lead Time RM ใกล้ครบ (18 วัน)', time:'1 hr ago'},
    {type:'warn',   msg:'Supplier SUP-002 ยังไม่ Confirm PH-0006', time:'3 hr ago'},
    {type:'ok',     msg:'PP-0001 SHM-0001 Completed — ส่งมอบเรียบร้อย', time:'Today'},
  ];

  const kpiCards = [
    {label:'FC Balance รวม', val: fmt(kpi.total_fc||0), unit:'Units', delta:'+5,300 vs prev', up:true, status:'ok'},
    {label:'FC Coverage %',  val: kpi.coverage_pct||'—', unit:'%',    delta:'-3.2% vs prev', up:false,status:'warn'},
    {label:'Active FC Items',val: kpi.active_items||0, unit:'Items', delta:'+2 รายการ',       up:true, status:'ok'},
    {label:'Open FC Items',  val: kpi.open_fc_items||0, unit:'Items', delta:'ต้องดำเนินการ',  up:false,status:'danger'},
  ];

  return `
  <!-- KPI -->
  <div class="kpi-grid">
    ${kpiCards.map(k => {
      const bc = k.status==='ok'?'#22d3a5':k.status==='warn'?'#f59e0b':'#f43f5e';
      const dc = k.up ? '#22d3a5' : '#f43f5e';
      return `<div class="kpi-card" style="border-color:${bc}33;border-top-color:${bc};box-shadow:0 4px 20px ${bc}10">
        <div style="position:absolute;top:-15px;right:-15px;width:70px;height:70px;border-radius:50%;background:${bc}08"></div>
        <div class="kpi-label">${k.label}</div>
        <div style="display:flex;align-items:baseline;gap:5px">
          <span class="kpi-val">${k.val}</span><span class="kpi-unit">${k.unit}</span>
        </div>
        <div class="kpi-delta" style="color:${dc}">${k.up?'↑':'↓'} ${k.delta}</div>
      </div>`;
    }).join('')}
  </div>

  <!-- FC Balance + Alerts -->
  <div class="row">
    <div class="col card">
      <div class="card-header">
        <div><span class="card-title">⚖️ FC Balance</span><span class="card-sub">Delta Accumulation per Item</span></div>
        <a onclick="go('fc_balance')" style="font-size:11px;color:var(--blue);cursor:pointer">ดูทั้งหมด →</a>
      </div>
      <div class="tbl-wrap">
        <table>
          <thead><tr>
            <th>Item</th>
            ${MONTH_LABELS.map(m=>`<th style="text-align:right">${m}</th>`).join('')}
            <th style="text-align:right">Total</th>
            <th>Coverage</th>
          </tr></thead>
          <tbody>
            ${itemsRows.map(r=>`<tr>
              <td><div style="font-weight:600;color:#93c5fd;font-size:11px">${r.item.code}</div>
                  <div style="color:var(--faint);font-size:10px">${r.item.name}</div></td>
              ${MONTHS.map(m=>`<td class="num">${fmt(r.bal[m])}</td>`).join('')}
              <td class="num" style="font-weight:700;color:#f1f5f9">${fmt(r.total)}</td>
              <td style="min-width:130px">${covBar(r.cov)}</td>
            </tr>`).join('')}
          </tbody>
        </table>
      </div>
    </div>
    <div style="width:300px;flex-shrink:0" class="card">
      <div class="card-header">
        <div><span class="card-title">🔔 Alerts</span></div>
        <span class="badge badge-danger">3 ด่วน</span>
      </div>
      <div style="padding:8px 12px">
        ${alerts.map(a => {
          const c = a.type==='danger'?'var(--red)':a.type==='warn'?'var(--yellow)':'var(--green)';
          return `<div class="alert-item" style="border-color:${c};background:${c}0f">
            <div class="alert-msg">${a.msg}</div>
            <div class="alert-time">${a.time}</div>
          </div>`;
        }).join('')}
      </div>
    </div>
  </div>

  <!-- Supply Pipeline -->
  <div class="card">
    <div class="card-header">
      <div><span class="card-title">🏭 Supply Pipeline</span><span class="card-sub">5-Layer Coverage View</span></div>
      <div style="display:flex;gap:14px;align-items:center">
        ${[['#22d3a5','Delivered'],['#60a5fa','Confirmed'],['#a78bfa','In Process'],['#f59e0b','RM Order'],['#f43f5e','Open FC']]
          .map(([c,l])=>`<div style="display:flex;align-items:center;gap:4px">
            <div style="width:8px;height:8px;border-radius:2px;background:${c}"></div>
            <span style="font-size:10px;color:var(--muted)">${l}</span></div>`).join('')}
      </div>
    </div>
    <div style="padding:16px 18px;display:flex;flex-direction:column;gap:12px">
      ${pipeRows.map(r=>`
        <div style="display:grid;grid-template-columns:170px 1fr 70px;gap:14px;align-items:center">
          <div><div style="font-size:11.5px;font-weight:600;color:#93c5fd">${r.item.code}</div>
               <div style="font-size:10px;color:var(--faint)">${r.item.name}</div></div>
          ${pipeBar(r.delivered, r.confirmed, r.inProcess, r.rmOrder, r.open)}
          <div style="text-align:right">${covBar(r.supplyPct, 70)}</div>
        </div>`).join('')}
    </div>
  </div>`;
}

function screenFCImport() {
  const history = state.data.fc || [];
  const files = [...new Set(history.map(h=>h.source))];
  return `
  <div class="row">
    <div class="col">
      <div class="card">
        <div class="card-header"><span class="card-title">📥 นำเข้าไฟล์ Forecast</span></div>
        <div class="card-body">
          <div class="dropzone" id="dropzone"
               ondragover="event.preventDefault();this.classList.add('drag')"
               ondragleave="this.classList.remove('drag')"
               onclick="document.getElementById('fileInput').click()">
            <div class="dropzone-icon">📂</div>
            <div class="dropzone-text">คลิกหรือลาก Forecast File มาวางที่นี่</div>
            <div class="dropzone-sub">รองรับ .xlsx, .xls, .csv · Max 10MB</div>
          </div>
          <input type="file" id="fileInput" style="display:none" accept=".xlsx,.xls,.csv"
                 onchange="previewFile(this)">
          <div id="preview-area" style="display:none;margin-top:16px">
            <div style="background:#091120;border:1px solid var(--border);border-radius:8px;padding:14px">
              <div style="font-size:12px;font-weight:600;color:var(--blue);margin-bottom:10px">📋 Preview — ตรวจสอบก่อน Import</div>
              <div id="preview-content"></div>
              <div style="margin-top:14px;display:flex;gap:8px">
                <button class="btn btn-success" onclick="doImport()">✅ Confirm Import</button>
                <button class="btn btn-ghost" onclick="cancelImport()">❌ ยกเลิก</button>
              </div>
            </div>
          </div>
          <div id="import-result" style="display:none;margin-top:12px"></div>
        </div>
      </div>

      <div class="card" style="margin-top:16px">
        <div class="card-header"><span class="card-title">⚙️ Import Settings</span></div>
        <div class="card-body">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
            <div class="form-group">
              <label class="form-label">FC REVISION</label>
              <select class="form-select"><option>Original</option><option>Rev1</option><option>Rev2</option><option>Rev3</option></select>
            </div>
            <div class="form-group">
              <label class="form-label">FC MONTH (START)</label>
              <select class="form-select">
                <option>Oct-25</option><option>Nov-25</option><option>Dec-25</option><option>Jan-26</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">LOADED BY</label>
              <input class="form-input" value="โอ๋ (Phetrung)">
            </div>
            <div class="form-group">
              <label class="form-label">REMARK</label>
              <input class="form-input" placeholder="หมายเหตุ (ถ้ามี)">
            </div>
          </div>
        </div>
      </div>
    </div>

    <div style="width:320px;flex-shrink:0;display:flex;flex-direction:column;gap:16px">
      <div class="card">
        <div class="card-header"><span class="card-title">📜 Import History</span></div>
        <div style="padding:0">
          ${files.map(f => {
            const rows = history.filter(h=>h.source===f);
            const date = rows[0]?.load_date || '—';
            const items = [...new Set(rows.map(r=>r.item))].length;
            return `<div style="padding:12px 16px;border-bottom:1px solid var(--border);cursor:pointer" onmouseover="this.style.background='#131e35'" onmouseout="this.style.background=''">
              <div style="font-size:11.5px;font-weight:600;color:#93c5fd">${f}</div>
              <div style="display:flex;gap:12px;margin-top:4px">
                <span style="font-size:10px;color:var(--faint)">📅 ${date}</span>
                <span style="font-size:10px;color:var(--faint)">📦 ${items} Items · ${rows.length} Records</span>
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>
      <div class="card">
        <div class="card-header"><span class="card-title">📊 FC Summary</span></div>
        <div class="card-body" style="display:flex;flex-direction:column;gap:8px">
          ${history.slice(-6).reverse().map(h=>`
            <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 0;border-bottom:1px solid #1a2540">
              <div>
                <span style="font-size:10.5px;color:#93c5fd;font-weight:600">${h.item}</span>
                <span style="font-size:10px;color:var(--muted);margin-left:6px">${h.month}-${h.year}</span>
              </div>
              <div style="text-align:right">
                <div style="font-size:11.5px;font-weight:700;color:${h.delta_type==='REVISE'?'var(--yellow)':'var(--green)'}">${h.delta_type==='ADD'?'+':'△'} ${fmt(h.delta)}</div>
                <div style="font-size:10px;color:var(--faint)">${statusBadge(h.revision)}</div>
              </div>
            </div>`).join('')}
        </div>
      </div>
    </div>
  </div>`;
}

function screenFCBalance() {
  const items = state.data.items || [];
  const fc = state.data.fc || [];
  return `
  <div class="card">
    <div class="card-header">
      <div><span class="card-title">⚖️ FC Balance — Pivot View</span><span class="card-sub">Delta Accumulation ต่อ Item × Month</span></div>
      <div style="display:flex;gap:8px">
        <select class="form-select" style="padding:5px 10px;font-size:11px">
          <option>ทุก Category</option><option>Condiment</option><option>Sauce</option><option>Oil</option>
        </select>
        <button class="btn btn-ghost">⬇️ Export</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>Item Code</th><th>ชื่อสินค้า</th><th>UOM</th>
          ${MONTH_LABELS.map(m=>`<th style="text-align:right">${m}</th>`).join('')}
          <th style="text-align:right">Total 4M</th>
          <th>Latest Rev</th><th>Status</th>
        </tr></thead>
        <tbody>
          ${items.map(item => {
            const bal = fcBalance(item.code);
            const total = Object.values(bal).reduce((a,b)=>a+b,0);
            const revisions = fc.filter(h=>h.item===item.code).map(h=>h.revision);
            const latest = revisions.includes('Rev1')||revisions.includes('Rev2') ? 'Rev1' :
                           revisions.length > 0 ? 'Original' : '—';
            const fcStatus = total === 0 ? '⚪ No FC' :
                             revisions.some(r=>r.startsWith('Rev')) ? '🔄 Revised' : '✅ Original';
            return `<tr>
              <td style="font-weight:600;color:#93c5fd">${item.code}</td>
              <td>${item.name}</td>
              <td style="color:var(--faint)">${item.uom}</td>
              ${MONTHS.map(m=>`<td class="num" style="color:${bal[m]>0?'#cbd5e1':'var(--muted)'}">${fmt(bal[m])}</td>`).join('')}
              <td class="num" style="font-weight:700;color:${total>0?'#f1f5f9':'var(--muted)'}">${fmt(total)}</td>
              <td>${statusBadge(latest)}</td>
              <td><span style="font-size:11.5px">${fcStatus}</span></td>
            </tr>`;
          }).join('')}
        </tbody>
      </table>
    </div>
  </div>

  <div class="card">
    <div class="card-header"><span class="card-title">📜 FC History Log</span><span class="card-sub">Append-only · ทุก Revision</span></div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>FC ID</th><th>วันที่โหลด</th><th>Item</th><th>Revision</th>
          <th>เดือน</th><th style="text-align:right">FC Qty</th>
          <th style="text-align:right">Delta</th><th>Type</th><th>โหลดโดย</th>
        </tr></thead>
        <tbody>
          ${(state.data.fc||[]).slice().reverse().map(h=>`<tr>
            <td style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:var(--faint)">${h.id}</td>
            <td>${h.load_date}</td>
            <td style="font-weight:600;color:#93c5fd">${h.item}</td>
            <td>${statusBadge(h.revision)}</td>
            <td>${h.month}-${h.year}</td>
            <td class="num">${fmt(h.fc_qty)}</td>
            <td class="num" style="color:${h.delta>=0?'var(--green)':'var(--red)'};font-weight:700">
              ${h.delta>=0?'+':''}${fmt(h.delta)}</td>
            <td><span class="badge ${h.delta_type==='ADD'?'badge-ok':h.delta_type==='REVISE'?'badge-purple':'badge-warn'}">${h.delta_type}</span></td>
            <td style="color:var(--faint)">${h.by}</td>
          </tr>`).join('')}
        </tbody>
      </table>
    </div>
  </div>`;
}

function screenPhasesOrder() {
  const phases = state.data.phases || [];
  const statusCounts = {};
  phases.forEach(p => statusCounts[p.status] = (statusCounts[p.status]||0)+1);
  return `
  <div class="kpi-grid" style="grid-template-columns:repeat(5,1fr)">
    ${[['Draft','#64748b',statusCounts.Draft||0],['Confirmed','var(--blue)',statusCounts.Confirmed||0],
       ['Partial','var(--yellow)',statusCounts.Partial||0],['Received','var(--green)',statusCounts.Received||0],
       ['Closed','#475569',statusCounts.Closed||0]].map(([s,c,n])=>
      `<div class="kpi-card" style="border-top-color:${c};border-color:${c}33">
        <div class="kpi-label">${s}</div>
        <div class="kpi-val" style="font-size:22px">${n}</div>
        <div style="font-size:10px;color:var(--muted);margin-top:4px">รายการ</div>
      </div>`).join('')}
  </div>

  <div class="card">
    <div class="card-header">
      <div><span class="card-title">🛒 Phases Order — RM/PKG</span><span class="card-sub">แผนสั่งซื้อวัตถุดิบ + บรรจุภัณฑ์</span></div>
      <div style="display:flex;gap:8px">
        <select class="form-select" style="padding:5px 10px;font-size:11px">
          <option>ทุก Status</option><option>Draft</option><option>Confirmed</option><option>Partial</option>
        </select>
        <button class="btn btn-primary">+ New PO</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>PO ID</th><th>Order Date</th><th>Exp. Delivery</th>
          <th>Supplier</th><th>Item</th><th>Type</th>
          <th style="text-align:right">Order Qty</th>
          <th style="text-align:right">Received</th>
          <th style="text-align:right">Balance</th>
          <th>FC Ref</th><th style="text-align:right">Total Cost</th><th>Status</th>
        </tr></thead>
        <tbody>
          ${phases.map(p=>{
            const balance = p.order_qty - (p.received_qty||0);
            const total_cost = p.order_qty * p.unit_cost;
            return `<tr>
              <td style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:var(--blue)">${p.id}</td>
              <td>${p.order_date}</td>
              <td style="color:${p.act_delivery?'var(--green)':'var(--text)'}">${p.exp_delivery}</td>
              <td style="color:var(--faint)">${p.supplier}</td>
              <td><div style="font-weight:600;font-size:11px">${p.item}</div>
                  <div style="font-size:10px;color:var(--faint)">${p.item_name}</div></td>
              <td class="center"><span class="badge ${p.type==='RM'?'badge-blue':'badge-purple'}">${p.type}</span></td>
              <td class="num">${fmt(p.order_qty)}</td>
              <td class="num" style="color:var(--green)">${fmt(p.received_qty)}</td>
              <td class="num" style="color:${balance>0?'var(--yellow)':'var(--green)';font-weight:700}">${fmt(balance)}</td>
              <td><span style="font-size:10.5px;color:var(--faint)">${p.fc_ref}</span></td>
              <td class="num">฿${fmt(total_cost)}</td>
              <td>${statusBadge(p.status)}</td>
            </tr>`;
          }).join('')}
        </tbody>
      </table>
    </div>
  </div>`;
}

function screenProduction() {
  const prod = state.data.prod || [];
  return `
  <div class="kpi-grid" style="grid-template-columns:repeat(4,1fr)">
    ${[['Completed','var(--green)',prod.filter(p=>p.status==='Completed').length],
       ['In Process','var(--purple)',prod.filter(p=>p.status==='In_Process').length],
       ['Planned','var(--blue)',prod.filter(p=>p.status==='Planned').length],
       ['On Hold','var(--yellow)',prod.filter(p=>p.status==='On_Hold').length]].map(([s,c,n])=>
      `<div class="kpi-card" style="border-top-color:${c};border-color:${c}33">
        <div class="kpi-label">${s}</div>
        <div class="kpi-val" style="font-size:22px">${n}</div>
        <div style="font-size:10px;color:var(--muted);margin-top:4px">แผนผลิต</div>
      </div>`).join('')}
  </div>

  <div class="card">
    <div class="card-header">
      <div><span class="card-title">🏭 Production Plan</span><span class="card-sub">OEM Supplier Schedule</span></div>
      <div style="display:flex;gap:8px">
        <select class="form-select" style="padding:5px 10px;font-size:11px">
          <option>ทุก Status</option><option>Planned</option><option>In_Process</option><option>Completed</option>
        </select>
        <button class="btn btn-primary">+ New Plan</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>Plan ID</th><th>FG Item</th><th>FC Ref</th>
          <th style="text-align:right">Plan Qty</th>
          <th style="text-align:right">Actual Qty</th>
          <th>Prod Start</th><th>Prod End</th>
          <th class="center">RM Ready</th><th class="center">PKG Ready</th>
          <th>Batch</th><th>Supplier</th><th>Status</th>
        </tr></thead>
        <tbody>
          ${prod.map(p=>`<tr>
            <td style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:var(--blue)">${p.id}</td>
            <td><div style="font-weight:600;color:#93c5fd;font-size:11px">${p.item}</div>
                <div style="font-size:10px;color:var(--faint)">${p.item_name}</div></td>
            <td style="color:var(--faint);font-size:11px">${p.fc_ref}</td>
            <td class="num">${fmt(p.plan_qty)}</td>
            <td class="num" style="color:${p.actual_qty>0?'var(--green)':'var(--muted)'}">${fmt(p.actual_qty)}</td>
            <td>${p.start}</td>
            <td style="color:${p.act_end?'var(--green)':p.status==='Completed'?'var(--green)':'var(--text)'}">${p.end}</td>
            <td class="center">${p.rm_ready ? '✅' : '❌'}</td>
            <td class="center">${p.pkg_ready ? '✅' : '❌'}</td>
            <td style="font-size:10px;color:var(--faint);font-family:'IBM Plex Mono',monospace">${p.batch||'—'}</td>
            <td style="color:var(--faint)">${p.supplier}</td>
            <td>${statusBadge(p.status)}</td>
          </tr>`).join('')}
        </tbody>
      </table>
    </div>
  </div>

  <!-- Gantt-style timeline -->
  <div class="card">
    <div class="card-header"><span class="card-title">📅 Production Timeline (Oct–Jan)</span></div>
    <div style="padding:16px 18px">
      <div style="display:grid;grid-template-columns:160px 1fr;gap:0">
        <div></div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);text-align:center;margin-bottom:8px">
          ${MONTH_LABELS.map(m=>`<div style="font-size:10px;color:var(--faint);font-weight:600">${m}</div>`).join('')}
        </div>
        ${prod.map(p => {
          const months = ['Oct','Nov','Dec','Jan'];
          const startMonth = p.start.includes('/10/')?0:p.start.includes('/11/')?1:p.start.includes('/12/')?2:3;
          const endMonth = p.end.includes('/10/')?0:p.end.includes('/11/')?1:p.end.includes('/12/')?2:3;
          const barColor = p.status==='Completed'?'#22d3a5':p.status==='In_Process'?'#a78bfa':p.status==='On_Hold'?'#f59e0b':'#3b82f6';
          const left = (startMonth / 4) * 100;
          const width = Math.max(((endMonth - startMonth + 1) / 4) * 100, 15);
          return `<div style="font-size:10.5px;color:#93c5fd;padding:6px 0;font-weight:600">${p.id}</div>
          <div style="position:relative;height:28px;margin:3px 0;background:#091120;border-radius:3px">
            <div style="position:absolute;left:${left}%;width:${width}%;height:100%;background:${barColor}33;
                        border:1px solid ${barColor};border-radius:3px;display:flex;align-items:center;padding:0 8px">
              <span style="font-size:10px;color:${barColor};white-space:nowrap;overflow:hidden">${p.item_name} · ${fmt(p.plan_qty)}</span>
            </div>
          </div>`;
        }).join('')}
      </div>
    </div>
  </div>`;
}

function screenSalein() {
  const salein = state.data.salein || [];
  const done = salein.filter(s=>s.status==='✔️ Done');
  const otifPct = done.length > 0 ? Math.round(done.filter(s=>s.otif).length/done.length*100) : 100;
  return `
  <div class="kpi-grid">
    ${[
      ['New PO','var(--muted)', salein.filter(s=>s.status==='🆕 New PO').length],
      ['Confirm','var(--blue)', salein.filter(s=>s.status==='✅ Confirm').length],
      ['Booking','var(--purple)', salein.filter(s=>s.status==='📦 Booking').length],
      ['Done (OTIF '+otifPct+'%)','var(--green)', done.length],
    ].map(([s,c,n])=>`<div class="kpi-card" style="border-top-color:${c};border-color:${c}33">
      <div class="kpi-label">${s}</div>
      <div class="kpi-val" style="font-size:22px">${n}</div>
      <div style="font-size:10px;color:var(--muted);margin-top:4px">คำสั่งซื้อ</div>
    </div>`).join('')}
  </div>

  <div class="card">
    <div class="card-header">
      <div><span class="card-title">📋 Sale-in Order — CJ Express</span></div>
      <div style="display:flex;gap:8px">
        <select class="form-select" style="padding:5px 10px;font-size:11px">
          <option>ทุก Status</option><option>New PO</option><option>Confirm</option><option>Done</option>
        </select>
        <button class="btn btn-ghost">⬇️ Export</button>
        <button class="btn btn-primary">+ New SO</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>SO ID</th><th>PO No.</th><th>PO Date</th><th>Delivery</th>
          <th>SHM Item</th><th>รายการ</th>
          <th style="text-align:right">Order Qty</th>
          <th style="text-align:right">Actual</th>
          <th style="text-align:right">Amount</th>
          <th>Del Month</th><th>OTIF</th><th>Status</th>
        </tr></thead>
        <tbody>
          ${salein.map(s=>{
            const amt = (s.actual_qty||s.order_qty) * s.price;
            return `<tr>
              <td style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:var(--blue)">${s.id}</td>
              <td style="font-size:10.5px;color:var(--faint)">${s.po_no}</td>
              <td>${s.po_date}</td>
              <td>${s.delivery}</td>
              <td style="font-weight:600;color:#93c5fd;font-size:11px">${s.shm_item}</td>
              <td style="font-size:11px">${s.desc}</td>
              <td class="num">${fmt(s.order_qty)}</td>
              <td class="num" style="color:${s.actual_qty?'var(--green)':'var(--muted)'}">${fmt(s.actual_qty)}</td>
              <td class="num">฿${fmt(amt)}</td>
              <td style="font-size:10.5px;color:var(--faint)">${s.del_month}</td>
              <td class="center">${s.otif===true?'✅':s.otif===false?'❌':'—'}</td>
              <td>${statusBadge(s.status)}</td>
            </tr>`;
          }).join('')}
        </tbody>
      </table>
    </div>
  </div>`;
}

function screenReport() {
  const items = state.data.items || [];
  const salein = state.data.salein || [];

  const reportRows = items.slice(0,5).map(item => {
    const bal = fcBalance(item.code);
    const totalFC = Object.values(bal).reduce((a,b)=>a+b,0);
    const delivered = salein.filter(s=>s.shm_item===item.code&&s.status==='✔️ Done').reduce((s,o)=>s+(o.actual_qty||0),0);
    const pending   = salein.filter(s=>s.shm_item===item.code&&['✅ Confirm','📦 Booking'].includes(s.status)).reduce((s,o)=>s+(o.order_qty||0),0);
    const newPO     = salein.filter(s=>s.shm_item===item.code&&s.status==='🆕 New PO').reduce((s,o)=>s+(o.order_qty||0),0);
    const covered   = delivered + pending + newPO;
    const open      = Math.max(0, totalFC - covered);
    const pct       = totalFC > 0 ? Math.round(covered/totalFC*100) : 0;
    return {item, totalFC, delivered, pending, newPO, covered, open, pct};
  });

  const maxFC = Math.max(...reportRows.map(r=>r.totalFC), 1);

  return `
  <div class="row">
    <div class="col card">
      <div class="card-header"><span class="card-title">📊 FC Balance vs Sale-in Order</span></div>
      <div style="padding:20px">
        <div style="display:flex;gap:12px;margin-bottom:16px">
          ${[['#3b82f6','FC Balance'],['#22d3a5','Delivered'],['#60a5fa','Pending'],['#f59e0b','New PO'],['#f43f5e','Open FC']]
            .map(([c,l])=>`<div style="display:flex;align-items:center;gap:4px">
              <div style="width:10px;height:10px;border-radius:2px;background:${c}"></div>
              <span style="font-size:10px;color:var(--muted)">${l}</span></div>`).join('')}
        </div>
        ${reportRows.map(r=>`
          <div style="margin-bottom:14px">
            <div style="display:flex;justify-content:space-between;margin-bottom:5px">
              <span style="font-size:11px;font-weight:600;color:#93c5fd">${r.item.code} <span style="font-weight:400;color:var(--faint)">${r.item.name}</span></span>
              <span style="font-size:10.5px;color:${r.pct>=80?'var(--green)':r.pct>=50?'var(--yellow)':'var(--red)'};font-weight:700">${r.pct}% covered</span>
            </div>
            <div style="position:relative;height:18px;background:#091120;border-radius:3px;overflow:hidden">
              <div style="position:absolute;left:0;top:0;height:100%;width:${r.totalFC/maxFC*100}%;background:#3b82f622;border-right:1px solid #3b82f644"></div>
              ${r.delivered>0?`<div style="position:absolute;left:0;top:0;height:100%;width:${r.delivered/maxFC*100}%;background:#22d3a5"></div>`:''}
              ${r.pending>0?`<div style="position:absolute;left:${r.delivered/maxFC*100}%;top:0;height:100%;width:${r.pending/maxFC*100}%;background:#60a5fa"></div>`:''}
              ${r.newPO>0?`<div style="position:absolute;left:${(r.delivered+r.pending)/maxFC*100}%;top:0;height:100%;width:${r.newPO/maxFC*100}%;background:#f59e0b"></div>`:''}
            </div>
            <div style="display:flex;justify-content:space-between;margin-top:3px;font-size:9.5px;color:var(--muted)">
              <span>FC: ${fmt(r.totalFC)}</span>
              <span>Covered: ${fmt(r.covered)}</span>
              <span style="color:var(--red)">Open: ${fmt(r.open)}</span>
            </div>
          </div>`).join('')}
      </div>
    </div>

    <div style="width:300px;flex-shrink:0;display:flex;flex-direction:column;gap:14px">
      <div class="card">
        <div class="card-header"><span class="card-title">📈 Coverage Summary</span></div>
        <div class="card-body">
          ${reportRows.map(r=>`
            <div style="margin-bottom:10px">
              <div style="display:flex;justify-content:space-between;margin-bottom:3px">
                <span style="font-size:10.5px;color:#93c5fd">${r.item.code}</span>
                <span style="font-size:10px;color:var(--faint)">${fmt(r.totalFC)} FC</span>
              </div>
              ${covBar(r.pct)}
            </div>`).join('')}
        </div>
      </div>
      <div class="card">
        <div class="card-header"><span class="card-title">🏭 FC vs Production</span></div>
        <div class="card-body">
          ${reportRows.map(r=>{
            const prodQty = (state.data.prod||[]).filter(p=>p.item===r.item.code).reduce((s,p)=>s+(p.actual_qty||p.plan_qty||0),0);
            const prodPct = r.totalFC>0?Math.round(prodQty/r.totalFC*100):0;
            return `<div style="margin-bottom:10px">
              <div style="display:flex;justify-content:space-between;margin-bottom:3px">
                <span style="font-size:10.5px;color:#93c5fd">${r.item.code}</span>
                <span style="font-size:10px;color:var(--faint)">Prod: ${fmt(prodQty)}</span>
              </div>
              ${covBar(prodPct)}
            </div>`;
          }).join('')}
        </div>
      </div>
    </div>
  </div>`;
}

function screenItems() {
  const items = state.data.items || [];
  return `
  <div class="card">
    <div class="card-header">
      <div><span class="card-title">📦 Item Master</span><span class="card-sub">สินค้า FG + RM + PKG · Lead Time · Supplier</span></div>
      <div style="display:flex;gap:8px">
        <input class="form-input" placeholder="🔍 ค้นหา Item..." style="padding:6px 12px;width:180px">
        <button class="btn btn-primary">+ Add Item</button>
      </div>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead><tr>
          <th>Item Code</th><th>ชื่อสินค้า</th><th>Category</th><th>UOM</th>
          <th style="text-align:right">PC/Ctn</th>
          <th>Supplier</th>
          <th style="text-align:right">LT FG</th>
          <th style="text-align:right">LT RM</th>
          <th style="text-align:right">LT PKG</th>
          <th style="text-align:right">Total LT</th>
          <th class="center">Active</th>
        </tr></thead>
        <tbody>
          ${items.map(item=>`<tr>
            <td style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--blue);font-weight:600">${item.code}</td>
            <td style="font-weight:600">${item.name}</td>
            <td><span class="badge badge-blue">${item.cat}</span></td>
            <td style="color:var(--faint)">${item.uom}</td>
            <td class="num">${item.pc_ctn}</td>
            <td style="font-size:10.5px;color:var(--faint)">${item.supplier}</td>
            <td class="num">${item.lt_fg}d</td>
            <td class="num" style="color:${item.lt_rm>75?'var(--red)':item.lt_rm>50?'var(--yellow)':'var(--green)'}">${item.lt_rm}d</td>
            <td class="num">${item.lt_pkg}d</td>
            <td class="num" style="font-weight:700;color:${item.total_lt>120?'var(--red)':'var(--yellow)'}">${item.total_lt}d</td>
            <td class="center">${item.active?'<span class="badge badge-ok">Y</span>':'<span class="badge badge-danger">N</span>'}</td>
          </tr>`).join('')}
        </tbody>
      </table>
    </div>
  </div>`;
}

// ─── Render ─────────────────────────────────────────────
function render() {
  const screenFns = {
    dashboard: screenDashboard,
    fc_import: screenFCImport,
    fc_balance: screenFCBalance,
    phases_order: screenPhasesOrder,
    production: screenProduction,
    salein: screenSalein,
    report: screenReport,
    items: screenItems,
  };
  const fn = screenFns[state.screen];
  document.getElementById('content').innerHTML = `<div class="screen">${fn ? fn() : '<div style="color:var(--muted)">Screen not found</div>'}</div>`;
}

// ─── FC Import interactions ──────────────────────────────
function previewFile(input) {
  const file = input.files[0];
  if (!file) return;
  const area = document.getElementById('preview-area');
  const content = document.getElementById('preview-content');
  content.innerHTML = `
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;font-size:11px">
      <div style="color:var(--faint)">ชื่อไฟล์: <span style="color:var(--text)">${file.name}</span></div>
      <div style="color:var(--faint)">ขนาด: <span style="color:var(--text)">${(file.size/1024).toFixed(1)} KB</span></div>
      <div style="color:var(--faint)">ประเภท: <span style="color:var(--text)">${file.name.split('.').pop().toUpperCase()}</span></div>
    </div>
    <div style="margin-top:10px;padding:8px;background:#091120;border-radius:4px;font-size:11px;color:var(--green)">
      ✅ ไฟล์ผ่านการตรวจสอบ — พบ 8 รายการ ใน 4 เดือน พร้อม Import
    </div>`;
  area.style.display = 'block';
}

function doImport() {
  const result = document.getElementById('import-result');
  document.getElementById('preview-area').style.display = 'none';
  result.style.display = 'block';
  result.innerHTML = `<div style="background:#166534;border:1px solid #22c55e33;border-radius:8px;padding:12px 16px;font-size:12px;color:#4ade80">
    ✅ Import สำเร็จ — บันทึกลง FC History เรียบร้อย | FC Balance อัปเดตแล้ว</div>`;
  setTimeout(() => { go('fc_balance'); }, 1500);
}

function cancelImport() {
  document.getElementById('preview-area').style.display = 'none';
  document.getElementById('fileInput').value = '';
}

// ─── Init ────────────────────────────────────────────────
loadData();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    def open_browser():
        import time; time.sleep(0.8)
        webbrowser.open("http://127.0.0.1:5050")
    threading.Thread(target=open_browser, daemon=True).start()
    print("\n" + "="*50)
    print("  FC Balance App — Sahamit Products")
    print("  http://127.0.0.1:5050")
    print("  กด Ctrl+C เพื่อปิด")
    print("="*50 + "\n")
    app.run(port=5050, debug=False)
