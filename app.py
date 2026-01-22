from __future__ import annotations

from pathlib import Path
import pandas as pd
from flask import Flask, request, jsonify, Response, render_template_string

BASE_DIR = Path(__file__).parent
PARQUET_PATH = BASE_DIR / "followup_FINAL.parquet"

app = Flask(__name__)
_DF: pd.DataFrame | None = None


# =====================
# DATA LOAD
# =====================
def load_df() -> pd.DataFrame:
    global _DF
    if _DF is None:
        _DF = pd.read_parquet(PARQUET_PATH)
        for c in _DF.columns:
            if _DF[c].dtype == "object":
                _DF[c] = _DF[c].fillna("")
    return _DF


# =====================
# HTML
# =====================
HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<title>Followup – Sheet1</title>

<style>
:root{
  --bg:#0b1220;
  --card:#111a2e;
  --border:#23304d;
  --text:#e6edf3;
  --muted:#9aa4b2;
  --accent:#5b8cff;
  --header:#0f1930;
}

body{
  margin:0;
  font-family: system-ui, -apple-system, Segoe UI, Arial;
  background:var(--bg);
  color:var(--text);
}

header{
  padding:14px 18px;
  border-bottom:1px solid var(--border);
  display:flex;
  align-items:center;
}

header h1{
  font-size:16px;
  margin:0;
  font-weight:600;
}

.meta{
  margin-left:auto;
  font-size:12px;
  color:var(--muted);
}

.wrap{
  padding:16px 18px;
}

.controls{
  display:flex;
  gap:10px;
  flex-wrap:wrap;
  align-items:center;
  margin-bottom:12px;
}

input, select, button{
  background:var(--card);
  color:var(--text);
  border:1px solid var(--border);
  border-radius:10px;
  padding:9px 12px;
}

input{ min-width:260px; }
button{ cursor:pointer; }

button.primary{
  background:var(--accent);
  color:#081022;
  font-weight:800;
  border:none;
}

/* ===== TABELA ===== */

.tablebox{
  border:1px solid var(--border);
  border-radius:14px;
  background:var(--card);
  overflow:hidden;
}

.scrollx{
  overflow:auto;
  max-height:70vh;
}

/* scrollbar bonita */
.scrollx::-webkit-scrollbar{ height:12px; width:12px; }
.scrollx::-webkit-scrollbar-track{
  background:rgba(255,255,255,.06);
  border-radius:999px;
}
.scrollx::-webkit-scrollbar-thumb{
  background:rgba(255,255,255,.22);
  border-radius:999px;
}
.scrollx::-webkit-scrollbar-thumb:hover{
  background:rgba(255,255,255,.35);
}
.scrollx{
  scrollbar-width: thin;
  scrollbar-color: rgba(255,255,255,.25) rgba(255,255,255,.06);
}

table{
  border-collapse:collapse;
  width:max-content;
  font-size:12px;
}

th, td{
  padding:8px 10px;
  border-bottom:1px solid var(--border);
  white-space:nowrap;
}

th{
  position:sticky;
  top:0;
  background:var(--header);
  cursor:pointer;
  z-index:2;
}

tr:hover td{
  background:rgba(91,140,255,.08);
}

/* ===== PAGINAÇÃO ===== */
.pager{
  display:flex;
  gap:10px;
  align-items:center;
  margin-top:10px;
  font-size:12px;
  color:var(--muted);
}
</style>
</head>

<body>

<header>
  <h1>Followup – Sheet1</h1>
  <div class="meta" id="meta">carregando…</div>
</header>

<div class="wrap">

  <div class="controls">
    <input id="q" placeholder="Buscar em tudo (SO, PN, Customer…)" />
    <select id="filter_col"></select>
    <input id="filter_val" placeholder="Filtro (contém)" />
    <select id="limit">
      <option>50</option>
      <option selected>100</option>
      <option>200</option>
      <option>500</option>
    </select>
    <button class="primary" onclick="apply()">Aplicar</button>
    <button onclick="exportCsv()">Exportar CSV</button>
  </div>

  <div class="tablebox">
    <div class="scrollx">
      <table id="tbl"></table>
    </div>
  </div>

  <div class="pager">
    <button onclick="prev()">←</button>
    <div>Página <span id="page">1</span></div>
    <button onclick="next()">→</button>
    <div id="sortmeta"></div>
  </div>

</div>

<script>
let state = { page:0, sort:"", dir:"asc", columns:[] };

async function init(){
  const r = await fetch("/api/columns");
  const data = await r.json();
  state.columns = data.columns;

  const sel = document.getElementById("filter_col");
  sel.innerHTML = "<option value=''>Filtro por coluna</option>" +
    state.columns.map(c => `<option value="${c}">${c}</option>`).join("");

  load();
}

function qs(){
  const p = new URLSearchParams();
  p.set("q", document.getElementById("q").value);
  p.set("filter_col", document.getElementById("filter_col").value);
  p.set("filter_val", document.getElementById("filter_val").value);
  p.set("limit", document.getElementById("limit").value);
  p.set("offset", state.page * parseInt(document.getElementById("limit").value));
  if(state.sort){
    p.set("sort", state.sort);
    p.set("dir", state.dir);
  }
  return p.toString();
}

async function load(){
  const r = await fetch("/api/rows?" + qs());
  const data = await r.json();

  document.getElementById("page").textContent = state.page + 1;
  document.getElementById("meta").textContent =
    `Total: ${data.total} | Mostrando: ${data.rows.length}`;
  document.getElementById("sortmeta").textContent =
    state.sort ? `Ordenado por ${state.sort} (${state.dir})` : "";

  const head = "<tr>" + data.columns.map(c =>
    `<th onclick="sortBy('${c.replace(/'/g,"\\'")}')">${c}</th>`
  ).join("") + "</tr>";

  const body = data.rows.map(row =>
    "<tr>" + row.map(v => `<td>${v ?? ""}</td>`).join("") + "</tr>"
  ).join("");

  document.getElementById("tbl").innerHTML = head + body;
}

function apply(){ state.page = 0; load(); }
function next(){ state.page++; load(); }
function prev(){ if(state.page>0){ state.page--; load(); } }

function sortBy(c){
  if(state.sort === c){
    state.dir = state.dir === "asc" ? "desc" : "asc";
  } else {
    state.sort = c;
    state.dir = "asc";
  }
  state.page = 0;
  load();
}

function exportCsv(){
  window.location = "/export.csv?" + qs();
}

init();
</script>

</body>
</html>
"""


# =====================
# ROUTES
# =====================
@app.get("/")
def index():
    return render_template_string(HTML)


@app.get("/api/columns")
def api_columns():
    return jsonify({"columns": list(load_df().columns)})


def apply_filters(df, q, col, val):
    d = df
    if q:
        q = q.lower()
        mask = False
        for c in d.columns:
            mask |= d[c].astype(str).str.lower().str.contains(q, na=False)
        d = d[mask]
    if col and val and col in d.columns:
        d = d[d[col].astype(str).str.lower().str.contains(val.lower(), na=False)]
    return d


@app.get("/api/rows")
def api_rows():
    df = load_df()

    q = request.args.get("q","")
    col = request.args.get("filter_col","")
    val = request.args.get("filter_val","")
    limit = int(request.args.get("limit",100))
    offset = int(request.args.get("offset",0))
    sort = request.args.get("sort","")
    direction = request.args.get("dir","asc")

    d = apply_filters(df, q, col, val)
    total = len(d)

    if sort and sort in d.columns:
        d = d.sort_values(sort, ascending=(direction!="desc"), kind="mergesort")

    page = d.iloc[offset:offset+limit].fillna("").astype(object)

    return jsonify({
        "total": total,
        "columns": list(page.columns),
        "rows": page.values.tolist()
    })


# =====================
# CSV EXPORT (ORDERED)
# =====================
@app.get("/export.csv")
def export_csv():
    df = load_df()

    q = request.args.get("q","")
    col = request.args.get("filter_col","")
    val = request.args.get("filter_val","")
    sort = request.args.get("sort","")
    direction = request.args.get("dir","asc")

    d = apply_filters(df, q, col, val)
    if sort and sort in d.columns:
        d = d.sort_values(sort, ascending=(direction!="desc"), kind="mergesort")

    preferred_first = [
        "SO_NUMBER","ITEM_NUMBER","PN","DATE_CREATED","ENTRY_DATE",
        "STATUS_CODE","CUSTOMER_NAME","VENDOR_NAME",
        "NEXT_SHIP_DATE","CUST_SHIP_DATE",
        "INVC_NUMBER","INVOICE_DATE",
        "RECEIVER_NUMBER","ARRIVAL_DATE",
        "PO_NUMBER","PO_ORDER_DATE","PO_NDEL_DATE",
        "QTY_ORDERED","QTY_INV","PENDING","UNIT_PRICE","Ext Price"
    ]

    first = [c for c in preferred_first if c in d.columns]
    rest = [c for c in d.columns if c not in first]
    d = d[first + rest]

    out = d.copy()
    for c in out.columns:
        out[c] = out[c].astype(str).replace({"nan":"","None":"","NaT":""})

    csv = out.to_csv(index=False, encoding="utf-8-sig", sep=";")
    return Response(
        csv,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition":"attachment; filename=followup_export.csv"}
    )


if __name__ == "__main__":
    app.run(debug=True)
