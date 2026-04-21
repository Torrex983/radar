#!/usr/bin/env python3
"""
Radar B3 — Análise Fundamentalista Profunda (Manual)
=====================================================
Servidor local para análise estilo research de Ações e FIIs da B3.

- Preenchimento 100% manual, organizado por pilares (como um analista faria).
- Sem API, sem crawler, sem dependências externas.
- Toda a lógica de valuation, scoring e diagnóstico roda no navegador.

Uso:
    python3 radar_analista.py
    Abra http://localhost:8080

Python 3.8+ requerido.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler

PORTA = 8080

HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Radar B3 — Análise Fundamentalista</title>
<style>
:root {
  --bg:#0b1220; --panel:#131b2e; --panel2:#0f1626; --border:#1f2a44;
  --text:#e6edf7; --muted:#8b98b3; --accent:#10b981; --accent2:#34d399;
  --danger:#ef4444; --warn:#f59e0b; --info:#3b82f6; --purple:#8b5cf6;
  --good:#10b981; --bad:#ef4444; --neutral:#64748b;
}
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg); color: var(--text); margin: 0; padding: 20px;
  min-height: 100vh;
}
.wrap { max-width: 1180px; margin: 0 auto; }
header {
  display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;
  padding: 16px 22px; background: linear-gradient(135deg, #0f1a30 0%, #0d1930 100%);
  border:1px solid var(--border); border-radius:12px; margin-bottom:18px;
}
header h1 { margin:0; font-size:22px; color:var(--accent); letter-spacing:.3px; }
header .sub { color:var(--muted); font-size:13px; margin-top:3px; }
.grid { display:grid; grid-template-columns:1fr; gap:18px; }
@media(min-width: 960px) { .grid { grid-template-columns: 420px 1fr; } }
.panel {
  background: var(--panel); border:1px solid var(--border); border-radius:12px;
  padding: 20px; box-shadow: 0 4px 14px rgba(0,0,0,.25);
}
.panel h2 { margin:0 0 14px 0; font-size:17px; color:#cbd5e1;
  padding-bottom:10px; border-bottom:1px solid var(--border); }

/* Tabs */
.tabs { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:14px; }
.tab {
  padding:8px 12px; background: var(--panel2); color:var(--muted);
  border:1px solid var(--border); border-radius:8px; cursor:pointer;
  font-size:12px; font-weight:600; user-select:none; transition:.15s;
}
.tab:hover { color:var(--text); border-color:#2a3652; }
.tab.active { background:var(--accent); color:#022; border-color:var(--accent); }
.tab-panel { display:none; }
.tab-panel.active { display:block; }

/* Form */
.section-title {
  font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
  color: var(--accent2); margin: 14px 0 8px 0; font-weight: 700;
}
.section-title:first-child { margin-top: 0; }
.row { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:8px; }
.row-3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:8px; }
.fg { margin-bottom: 8px; }
.fg label { display:block; font-size:11px; color:var(--muted); margin-bottom:3px;
  text-transform:uppercase; letter-spacing:.4px; font-weight:600; }
.fg label .hint { text-transform:none; letter-spacing:0; color:#64748b;
  font-weight:400; margin-left:4px; }
.fg input, .fg select, .fg textarea {
  width:100%; padding: 9px 10px; background:var(--panel2); border:1px solid var(--border);
  border-radius:6px; color:var(--text); font-size:13px; font-family:inherit;
}
.fg textarea { resize:vertical; min-height:70px; }
.fg input:focus, .fg select:focus, .fg textarea:focus {
  outline:none; border-color:var(--accent); background:#0a1220;
}
.btn {
  width:100%; padding: 13px; margin-top:14px; background: var(--accent);
  color:#002116; border:none; border-radius:8px; font-weight:700;
  font-size:14px; cursor:pointer; transition:.2s;
}
.btn:hover { background: var(--accent2); }
.btn.sec { background: var(--panel2); color: var(--text); border:1px solid var(--border); }
.btn.sec:hover { background:#1a2540; }

/* Results */
#resultado { min-height: 200px; }
.placeholder {
  text-align:center; padding: 60px 30px; color: var(--muted);
  border: 2px dashed var(--border); border-radius: 10px;
}
.placeholder .icon { font-size:48px; margin-bottom:10px; opacity:.5; }

.rep-head {
  display:flex; align-items:flex-start; justify-content:space-between;
  flex-wrap:wrap; gap:14px; padding-bottom:16px; border-bottom:1px solid var(--border);
  margin-bottom:18px;
}
.rep-head .title-block h2 { margin:0; font-size:22px; color:var(--text); border:none; padding:0; }
.rep-head .title-block .ticker { color:var(--accent); font-weight:700; }
.rep-head .title-block .meta { color:var(--muted); font-size:13px; margin-top:4px; }
.verdict-box {
  text-align:center; padding:10px 16px; border-radius:10px; min-width:180px;
  border:2px solid;
}
.verdict-box .label { font-size:10px; text-transform:uppercase; letter-spacing:1.2px; opacity:.8; }
.verdict-box .value { font-size:16px; font-weight:800; margin-top:2px; }
.v-buy   { background: rgba(16,185,129,.12); border-color:var(--good); color:var(--good); }
.v-hold  { background: rgba(245,158,11,.12); border-color:var(--warn); color:var(--warn); }
.v-sell  { background: rgba(239,68,68,.12); border-color:var(--bad); color:var(--bad); }
.v-wait  { background: rgba(100,116,139,.15); border-color:var(--neutral); color:#94a3b8; }

.kpi-grid { display:grid; gap:12px; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); margin-bottom:18px; }
.kpi {
  background: var(--panel2); border:1px solid var(--border); border-left:3px solid var(--accent);
  padding:12px 14px; border-radius:8px;
}
.kpi.fii { border-left-color: var(--info); }
.kpi .k { color:var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.7px; }
.kpi .v { font-size:19px; font-weight:700; margin-top:3px; }
.kpi .s { font-size:11px; color:var(--muted); margin-top:2px; }
.kpi .s.up { color: var(--good); } .kpi .s.down { color: var(--bad); }

/* Score */
.score-wrap {
  display:grid; grid-template-columns: 130px 1fr; gap:18px; align-items:center;
  background: var(--panel2); border:1px solid var(--border); border-radius:10px;
  padding:16px; margin-bottom:18px;
}
@media(max-width:600px){ .score-wrap { grid-template-columns: 1fr; text-align:center; } }
.score-circle {
  width:120px; height:120px; border-radius:50%; display:flex;
  flex-direction:column; align-items:center; justify-content:center;
  font-weight:800; border:5px solid; margin:0 auto;
}
.score-circle .big { font-size:32px; line-height:1; }
.score-circle .small { font-size:11px; opacity:.7; margin-top:2px; font-weight:600; }
.s-excellent { border-color: var(--good); color: var(--good); background:rgba(16,185,129,.07); }
.s-good     { border-color: #60a5fa;   color:#60a5fa;    background:rgba(96,165,250,.07); }
.s-ok       { border-color: var(--warn); color: var(--warn); background:rgba(245,158,11,.07); }
.s-bad      { border-color: var(--bad);  color: var(--bad);  background:rgba(239,68,68,.07); }

.pilares { display:grid; gap:8px; }
.pilar-row { display:grid; grid-template-columns: 120px 1fr 55px; gap:10px; align-items:center;
  font-size:12px; }
.pilar-row .n { color:#cbd5e1; font-weight:600; }
.pilar-row .bar { height:8px; background:var(--panel); border:1px solid var(--border);
  border-radius:20px; overflow:hidden; position:relative; }
.pilar-row .bar > span {
  display:block; height:100%; background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
}
.pilar-row .pts { text-align:right; color:var(--muted); font-size:11px; font-weight:600; }

/* Bloco */
.block { margin-top: 18px; }
.block h3 {
  font-size: 13px; text-transform: uppercase; letter-spacing: 1px;
  color: var(--muted); margin: 0 0 10px 0; padding-bottom: 6px;
  border-bottom: 1px solid var(--border);
}

.twocol { display:grid; gap:14px; grid-template-columns: 1fr 1fr; }
@media(max-width:700px){ .twocol { grid-template-columns: 1fr; } }

.diag-list { list-style:none; padding:0; margin:0; }
.diag-list li {
  padding:9px 12px; border-radius:6px; margin-bottom:6px; font-size:13px;
  display:flex; gap:8px; align-items:flex-start; line-height:1.4;
}
.list-good li { background: rgba(16,185,129,.08); border-left:3px solid var(--good); }
.list-bad  li { background: rgba(239,68,68,.08);  border-left:3px solid var(--bad); }
.list-neutral li { background: rgba(100,116,139,.1); border-left:3px solid var(--neutral); }
.diag-list .mark { font-weight:800; flex-shrink:0; }

/* Critérios detalhados */
.crit-table {
  width:100%; border-collapse: collapse; font-size:12px;
}
.crit-table th, .crit-table td {
  text-align:left; padding:8px 10px; border-bottom:1px solid var(--border);
}
.crit-table th { color: var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.7px; }
.crit-table td.pts { text-align:right; font-weight:700; font-family:"SF Mono", monospace; }
.pts-pos { color: var(--good); } .pts-neg { color: var(--bad); } .pts-neu { color: var(--muted); }
.cat-tag {
  display:inline-block; padding:2px 8px; border-radius:20px; font-size:10px;
  font-weight:700; text-transform:uppercase; letter-spacing:.5px;
}
.cat-valor { background: rgba(59,130,246,.15); color:#60a5fa; }
.cat-rent  { background: rgba(16,185,129,.15); color:#34d399; }
.cat-solidez { background: rgba(139,92,246,.15); color:#a78bfa; }
.cat-div { background: rgba(245,158,11,.15); color:#fbbf24; }
.cat-cres { background: rgba(236,72,153,.15); color:#f472b6; }
.cat-fii { background: rgba(6,182,212,.15); color:#22d3ee; }
.cat-gov { background: rgba(100,116,139,.25); color:#cbd5e1; }
.cat-tim { background: rgba(244,114,182,.15); color:#f9a8d4; }
.cat-quali { background: rgba(168,85,247,.15); color:#c084fc; }

/* Zonas de preço */
.price-zones {
  display:grid; grid-template-columns: repeat(4, 1fr); gap:8px; margin-top:8px;
}
@media(max-width:700px){ .price-zones { grid-template-columns: 1fr 1fr; } }
.zone { padding:10px; border-radius:8px; text-align:center; border:1px solid; }
.zone .z-label { font-size:10px; text-transform:uppercase; letter-spacing:.5px; opacity:.8; }
.zone .z-value { font-size:15px; font-weight:700; margin-top:3px; }
.zone .z-desc { font-size:10px; opacity:.7; margin-top:2px; }
.zone.bg-good { background: rgba(16,185,129,.1); border-color: var(--good); color: var(--good); }
.zone.bg-ok   { background: rgba(96,165,250,.1); border-color: #60a5fa; color: #60a5fa; }
.zone.bg-warn { background: rgba(245,158,11,.1); border-color: var(--warn); color: var(--warn); }
.zone.bg-bad  { background: rgba(239,68,68,.1); border-color: var(--bad); color: var(--bad); }

.tese-box {
  background: var(--panel2); border:1px solid var(--border); border-radius:8px;
  padding:12px 14px; font-size:13px; line-height:1.55; color:#cbd5e1;
  white-space: pre-wrap;
}

.foot {
  margin-top:20px; padding-top:14px; border-top:1px solid var(--border);
  color:var(--muted); font-size:11px; line-height:1.6;
}

.hidden { display:none !important; }
.actions { display:flex; gap:10px; margin-top:14px; }
.actions .btn { margin-top:0; flex:1; }

.badge {
  display:inline-block; padding:2px 7px; border-radius:4px;
  font-size:10px; font-weight:700; margin-left:6px; text-transform:uppercase; letter-spacing:.5px;
}
.badge.good { background:rgba(16,185,129,.15); color:var(--good); }
.badge.bad { background:rgba(239,68,68,.15); color:var(--bad); }
.badge.warn { background:rgba(245,158,11,.15); color:var(--warn); }
.badge.info { background:rgba(59,130,246,.15); color:var(--info); }
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <h1>📊 Radar B3 · Análise Fundamentalista Profunda</h1>
    <div class="sub">Avaliação multi-pilar de Ações e FIIs no estilo relatório de research · 100% offline · Preenchimento manual</div>
  </div>
</header>

<div class="grid">
  <!-- ====== FORMULÁRIO ====== -->
  <div class="panel">
    <h2>Formulário de Análise</h2>

    <div class="tabs" id="tabs">
      <div class="tab active" data-tab="ident">1. Identificação</div>
      <div class="tab" data-tab="mercado">2. Mercado</div>
      <div class="tab" data-tab="valuation">3. Valuation</div>
      <div class="tab" data-tab="rent">4. Rentabilidade</div>
      <div class="tab" data-tab="solidez">5. Solidez</div>
      <div class="tab" data-tab="cres">6. Crescimento</div>
      <div class="tab" data-tab="div">7. Dividendos</div>
      <div class="tab tab-fii" data-tab="fii">8. Dados FII</div>
      <div class="tab" data-tab="quali">9. Qualitativo</div>
    </div>

    <!-- IDENTIFICAÇÃO -->
    <div class="tab-panel active" data-tab="ident">
      <div class="row">
        <div class="fg">
          <label>Tipo de Ativo</label>
          <select id="tipo">
            <option value="acao">Ação (Empresa)</option>
            <option value="fii">Fundo Imobiliário (FII)</option>
          </select>
        </div>
        <div class="fg">
          <label>Ticker <span class="hint">ex: PETR4, MXRF11</span></label>
          <input id="ticker" style="text-transform:uppercase" placeholder="XXXX4">
        </div>
      </div>
      <div class="fg">
        <label>Nome / Razão Social</label>
        <input id="empresa" placeholder="Ex: Petróleo Brasileiro S.A.">
      </div>
      <div class="row">
        <div class="fg">
          <label>Setor</label>
          <input id="setor" placeholder="Ex: Energia">
        </div>
        <div class="fg">
          <label>Subsetor / Segmento</label>
          <input id="subsetor" placeholder="Ex: Exploração e Refino">
        </div>
      </div>
      <div class="row">
        <div class="fg acao-only">
          <label>Governança</label>
          <select id="governanca">
            <option value="">— Selecione —</option>
            <option value="nm">Novo Mercado</option>
            <option value="n2">Nível 2</option>
            <option value="n1">Nível 1</option>
            <option value="tradicional">Tradicional</option>
            <option value="bdr">BDR</option>
          </select>
        </div>
        <div class="fg acao-only">
          <label>Tag Along (%) <span class="hint">proteção minoritário</span></label>
          <input id="tag_along" type="number" step="any" placeholder="80 ou 100">
        </div>
      </div>
      <div class="row">
        <div class="fg">
          <label>Tempo de Mercado (anos)</label>
          <input id="anos_mercado" type="number" step="any" placeholder="15">
        </div>
        <div class="fg">
          <label>Data-base da análise</label>
          <input id="data_base" type="date">
        </div>
      </div>
    </div>

    <!-- MERCADO -->
    <div class="tab-panel" data-tab="mercado">
      <div class="row">
        <div class="fg">
          <label>Preço Atual (R$) *</label>
          <input id="preco" type="number" step="any" placeholder="32.50">
        </div>
        <div class="fg">
          <label>Valor de Mercado (R$ bi) <span class="hint">market cap</span></label>
          <input id="market_cap" type="number" step="any" placeholder="150">
        </div>
      </div>
      <div class="row">
        <div class="fg">
          <label>Máxima 52 semanas</label>
          <input id="hi52" type="number" step="any" placeholder="38.00">
        </div>
        <div class="fg">
          <label>Mínima 52 semanas</label>
          <input id="lo52" type="number" step="any" placeholder="26.00">
        </div>
      </div>
      <div class="row">
        <div class="fg">
          <label>Volume Médio Diário (R$ mi)</label>
          <input id="volume" type="number" step="any" placeholder="50">
        </div>
        <div class="fg acao-only">
          <label>Beta (5 anos) <span class="hint">vs Ibovespa</span></label>
          <input id="beta" type="number" step="any" placeholder="1.0">
        </div>
      </div>
      <div class="row acao-only">
        <div class="fg">
          <label>Free Float (%)</label>
          <input id="free_float" type="number" step="any" placeholder="40">
        </div>
        <div class="fg">
          <label>Nº Ações (milhões)</label>
          <input id="qtd_acoes" type="number" step="any" placeholder="5000">
        </div>
      </div>
      <div class="row fii-only hidden">
        <div class="fg">
          <label>Nº Cotas (mil)</label>
          <input id="qtd_cotas" type="number" step="any" placeholder="50000">
        </div>
        <div class="fg">
          <label>Nº de Cotistas</label>
          <input id="cotistas" type="number" step="any" placeholder="100000">
        </div>
      </div>
    </div>

    <!-- VALUATION -->
    <div class="tab-panel" data-tab="valuation">
      <div class="row">
        <div class="fg">
          <label>VPA (Valor Patrimonial/Ação) *</label>
          <input id="vpa" type="number" step="any" placeholder="18.50">
        </div>
        <div class="fg acao-only">
          <label>LPA (Lucro/Ação - 12m) *</label>
          <input id="lpa" type="number" step="any" placeholder="4.20">
        </div>
      </div>
      <div class="row">
        <div class="fg">
          <label>P/VP <span class="hint">(auto se deixar vazio)</span></label>
          <input id="pvp" type="number" step="any" placeholder="calcula automático">
        </div>
        <div class="fg acao-only">
          <label>P/L <span class="hint">(auto se deixar vazio)</span></label>
          <input id="pl" type="number" step="any" placeholder="calcula automático">
        </div>
      </div>
      <div class="acao-only">
        <div class="row">
          <div class="fg">
            <label>EV/EBITDA</label>
            <input id="ev_ebitda" type="number" step="any" placeholder="6.5">
          </div>
          <div class="fg">
            <label>P/EBITDA</label>
            <input id="p_ebitda" type="number" step="any" placeholder="5.0">
          </div>
        </div>
        <div class="row">
          <div class="fg">
            <label>P/Receita (P/S)</label>
            <input id="p_sales" type="number" step="any" placeholder="1.2">
          </div>
          <div class="fg">
            <label>PEG Ratio <span class="hint">P/L ÷ crescimento</span></label>
            <input id="peg" type="number" step="any" placeholder="1.5">
          </div>
        </div>
      </div>
      <div class="fg fii-only hidden">
        <label>Valor Patrimonial Total do Fundo (R$ mi) <span class="hint">opcional</span></label>
        <input id="pl_fundo" type="number" step="any" placeholder="2500">
      </div>
    </div>

    <!-- RENTABILIDADE (ações) -->
    <div class="tab-panel" data-tab="rent">
      <div class="acao-only">
        <div class="row-3">
          <div class="fg">
            <label>ROE (%)</label>
            <input id="roe" type="number" step="any" placeholder="18">
          </div>
          <div class="fg">
            <label>ROIC (%) <span class="hint">retorno capital</span></label>
            <input id="roic" type="number" step="any" placeholder="15">
          </div>
          <div class="fg">
            <label>ROA (%)</label>
            <input id="roa" type="number" step="any" placeholder="8">
          </div>
        </div>
        <div class="row-3">
          <div class="fg">
            <label>Margem Bruta (%)</label>
            <input id="m_bruta" type="number" step="any" placeholder="40">
          </div>
          <div class="fg">
            <label>Margem EBITDA (%)</label>
            <input id="m_ebitda" type="number" step="any" placeholder="25">
          </div>
          <div class="fg">
            <label>Margem Líquida (%)</label>
            <input id="m_liq" type="number" step="any" placeholder="15">
          </div>
        </div>
        <div class="fg">
          <label>Giro do Ativo (x) <span class="hint">receita ÷ ativo total</span></label>
          <input id="giro_ativo" type="number" step="any" placeholder="0.8">
        </div>
      </div>
      <div class="fii-only hidden" style="color:var(--muted); font-size:13px; padding:12px;">
        Rentabilidade para FIIs é avaliada via Dividend Yield, Cap Rate e consistência dos rendimentos.
        Preencha esses campos na aba <strong>Dividendos</strong> e <strong>Dados FII</strong>.
      </div>
    </div>

    <!-- SOLIDEZ -->
    <div class="tab-panel" data-tab="solidez">
      <div class="acao-only">
        <div class="section-title">Endividamento</div>
        <div class="row">
          <div class="fg">
            <label>Dívida Líquida / EBITDA</label>
            <input id="div_ebitda" type="number" step="any" placeholder="1.5">
          </div>
          <div class="fg">
            <label>Dívida Líquida / Patrimônio</label>
            <input id="div_pl" type="number" step="any" placeholder="0.5">
          </div>
        </div>
        <div class="row">
          <div class="fg">
            <label>Cobertura de Juros (x) <span class="hint">EBIT ÷ juros</span></label>
            <input id="cob_juros" type="number" step="any" placeholder="5">
          </div>
          <div class="fg">
            <label>Caixa / Dívida CP (x)</label>
            <input id="caixa_dcp" type="number" step="any" placeholder="1.2">
          </div>
        </div>
        <div class="section-title">Liquidez</div>
        <div class="row">
          <div class="fg">
            <label>Liquidez Corrente</label>
            <input id="liq_corr" type="number" step="any" placeholder="1.8">
          </div>
          <div class="fg">
            <label>Liquidez Seca</label>
            <input id="liq_seca" type="number" step="any" placeholder="1.2">
          </div>
        </div>
      </div>
      <div class="fii-only hidden">
        <div class="section-title">Estrutura de Capital do FII</div>
        <div class="row">
          <div class="fg">
            <label>Alavancagem (%) <span class="hint">se houver</span></label>
            <input id="alavancagem_fii" type="number" step="any" placeholder="0">
          </div>
          <div class="fg">
            <label>Caixa Disponível (R$ mi)</label>
            <input id="caixa_fii" type="number" step="any" placeholder="20">
          </div>
        </div>
      </div>
    </div>

    <!-- CRESCIMENTO -->
    <div class="tab-panel" data-tab="cres">
      <div class="acao-only">
        <div class="section-title">Histórico (5 anos)</div>
        <div class="row">
          <div class="fg">
            <label>CAGR Receita 5a (%)</label>
            <input id="cagr_rec" type="number" step="any" placeholder="8">
          </div>
          <div class="fg">
            <label>CAGR EBITDA 5a (%)</label>
            <input id="cagr_ebitda" type="number" step="any" placeholder="10">
          </div>
        </div>
        <div class="row">
          <div class="fg">
            <label>CAGR Lucro Líquido 5a (%)</label>
            <input id="cagr_lucro" type="number" step="any" placeholder="12">
          </div>
          <div class="fg">
            <label>CAGR Patrimônio 5a (%)</label>
            <input id="cagr_pl" type="number" step="any" placeholder="9">
          </div>
        </div>
        <div class="section-title">Projeção / Guidance</div>
        <div class="fg">
          <label>Crescimento esperado 3a (% a.a.) <span class="hint">estimativa</span></label>
          <input id="cres_futuro" type="number" step="any" placeholder="7">
        </div>
      </div>
      <div class="fii-only hidden">
        <div class="fg">
          <label>Crescimento do Patrimônio 3a (%) <span class="hint">via emissões/reavaliação</span></label>
          <input id="cagr_patrim_fii" type="number" step="any" placeholder="15">
        </div>
        <div class="fg">
          <label>Crescimento do Rendimento 3a (%)</label>
          <input id="cres_rend_fii" type="number" step="any" placeholder="5">
        </div>
      </div>
    </div>

    <!-- DIVIDENDOS -->
    <div class="tab-panel" data-tab="div">
      <div class="row">
        <div class="fg">
          <label>DY 12m (%) *</label>
          <input id="dy" type="number" step="any" placeholder="7.5">
        </div>
        <div class="fg">
          <label>DY Médio 5 anos (%)</label>
          <input id="dy_5a" type="number" step="any" placeholder="6">
        </div>
      </div>
      <div class="row acao-only">
        <div class="fg">
          <label>Payout (%) <span class="hint">% do lucro distribuído</span></label>
          <input id="payout" type="number" step="any" placeholder="50">
        </div>
        <div class="fg">
          <label>Anos Consecutivos Pagando</label>
          <input id="anos_div" type="number" step="any" placeholder="10">
        </div>
      </div>
      <div class="row fii-only hidden">
        <div class="fg">
          <label>Último Rendimento (R$/cota)</label>
          <input id="ult_rend_fii" type="number" step="any" placeholder="0.10">
        </div>
        <div class="fg">
          <label>Meses Consec. Pagando</label>
          <input id="meses_rend_fii" type="number" step="any" placeholder="36">
        </div>
      </div>
      <div class="fg">
        <label>CAGR Dividendos 5a (%) <span class="hint">crescimento dos proventos</span></label>
        <input id="cagr_div" type="number" step="any" placeholder="8">
      </div>
      <div class="fg">
        <label>Proventos pagos por ano (R$) <span class="hint">uma linha por ano: 2023=2.10</span></label>
        <textarea id="hist_div" placeholder="2024=2.30&#10;2023=2.10&#10;2022=1.85&#10;2021=1.50&#10;2020=0.95"></textarea>
      </div>
    </div>

    <!-- FII -->
    <div class="tab-panel" data-tab="fii">
      <div class="fii-only hidden">
        <div class="fg">
          <label>Tipo de FII</label>
          <select id="tipo_fii">
            <option value="">— Selecione —</option>
            <option value="tijolo-log">Tijolo — Logístico</option>
            <option value="tijolo-laje">Tijolo — Lajes Corporativas</option>
            <option value="tijolo-shop">Tijolo — Shoppings</option>
            <option value="tijolo-renda">Tijolo — Renda Urbana / Varejo</option>
            <option value="tijolo-resid">Tijolo — Residencial</option>
            <option value="tijolo-hosp">Tijolo — Hospitalar / Educacional</option>
            <option value="tijolo-agro">Tijolo — Agro / Rural</option>
            <option value="papel-cri">Papel — CRI (Recebíveis)</option>
            <option value="hibrido">Híbrido</option>
            <option value="fof">FoF (Fundo de Fundos)</option>
            <option value="desenv">Desenvolvimento</option>
          </select>
        </div>
        <div class="row">
          <div class="fg">
            <label>Gestora</label>
            <input id="gestora" placeholder="Ex: XP Asset">
          </div>
          <div class="fg">
            <label>Administradora</label>
            <input id="admin_fii" placeholder="Ex: BTG Pactual">
          </div>
        </div>

        <div class="section-title">Portfólio — Tijolo</div>
        <div class="row-3">
          <div class="fg">
            <label>Vacância Física (%)</label>
            <input id="vac_fisica" type="number" step="any" placeholder="5">
          </div>
          <div class="fg">
            <label>Vacância Financeira (%)</label>
            <input id="vac_financeira" type="number" step="any" placeholder="4">
          </div>
          <div class="fg">
            <label>Inadimplência (%)</label>
            <input id="inadim_fii" type="number" step="any" placeholder="1.5">
          </div>
        </div>
        <div class="row-3">
          <div class="fg">
            <label>Nº Imóveis</label>
            <input id="n_imoveis" type="number" step="any" placeholder="8">
          </div>
          <div class="fg">
            <label>Nº Inquilinos</label>
            <input id="n_inquilinos" type="number" step="any" placeholder="25">
          </div>
          <div class="fg">
            <label>Maior Inquilino (% receita)</label>
            <input id="maior_inquilino" type="number" step="any" placeholder="15">
          </div>
        </div>
        <div class="row">
          <div class="fg">
            <label>Contratos Atípicos (%) <span class="hint">vencimento longo</span></label>
            <input id="perc_atipico" type="number" step="any" placeholder="60">
          </div>
          <div class="fg">
            <label>Prazo Médio de Contrato (anos)</label>
            <input id="prazo_contr" type="number" step="any" placeholder="5">
          </div>
        </div>
        <div class="fg">
          <label>Cap Rate (%) <span class="hint">renda/valor imóvel</span></label>
          <input id="cap_rate" type="number" step="any" placeholder="8">
        </div>

        <div class="section-title">Portfólio — Papel / CRI</div>
        <div class="row">
          <div class="fg">
            <label>% Carteira em CRI</label>
            <input id="perc_cri" type="number" step="any" placeholder="0">
          </div>
          <div class="fg">
            <label>LTV Médio (%) <span class="hint">loan-to-value</span></label>
            <input id="ltv" type="number" step="any" placeholder="60">
          </div>
        </div>
        <div class="fg">
          <label>Indexação predominante</label>
          <select id="indexador">
            <option value="">— N/A —</option>
            <option value="ipca">IPCA +</option>
            <option value="cdi">CDI +</option>
            <option value="igpm">IGP-M +</option>
            <option value="misto">Misto</option>
          </select>
        </div>

        <div class="section-title">Taxas</div>
        <div class="row">
          <div class="fg">
            <label>Taxa de Administração (% a.a.)</label>
            <input id="taxa_adm" type="number" step="any" placeholder="1.0">
          </div>
          <div class="fg">
            <label>Taxa de Gestão (% a.a.)</label>
            <input id="taxa_gestao" type="number" step="any" placeholder="0">
          </div>
        </div>
        <div class="fg">
          <label>Taxa de Performance? <span class="hint">regra resumida</span></label>
          <input id="taxa_perf" placeholder="Ex: 20% do que exceder IPCA+6%">
        </div>
      </div>
      <div class="acao-only" style="color:var(--muted); font-size:13px; padding:12px;">
        Aba exclusiva de FII. Selecione "Fundo Imobiliário" no campo Tipo de Ativo (aba Identificação).
      </div>
    </div>

    <!-- QUALITATIVO -->
    <div class="tab-panel" data-tab="quali">
      <div class="fg">
        <label>Tese de Investimento <span class="hint">por que comprar?</span></label>
        <textarea id="tese" placeholder="Resuma a tese: vantagens competitivas, moat, posicionamento, catalisadores..."></textarea>
      </div>
      <div class="fg">
        <label>Principais Riscos</label>
        <textarea id="riscos_obs" placeholder="Risco regulatório, concorrência, câmbio, commodities, concentração, etc."></textarea>
      </div>
      <div class="fg">
        <label>Observações / Contexto Macro</label>
        <textarea id="observacoes" placeholder="Ciclo econômico, taxa Selic, setor aquecido/desaquecido, etc."></textarea>
      </div>
      <div class="fg">
        <label>Fonte dos dados</label>
        <input id="fonte" placeholder="Ex: Status Invest, RI da empresa, Fundamentus, Relatório Gerencial">
      </div>
    </div>

    <div class="actions">
      <button class="btn" onclick="analisar()">Gerar Análise</button>
      <button class="btn sec" onclick="limpar()">Limpar</button>
    </div>
  </div>

  <!-- ====== RESULTADOS ====== -->
  <div class="panel">
    <h2>Relatório de Research</h2>
    <div id="resultado">
      <div class="placeholder">
        <div class="icon">📋</div>
        <div style="font-size:15px; margin-bottom:6px;">Preencha o formulário e clique em <strong>Gerar Análise</strong></div>
        <div style="font-size:12px;">Campos com * são essenciais. Quanto mais dados, mais profunda a análise.</div>
      </div>
    </div>
  </div>
</div>
</div>

<script>
// ============== UTILIDADES ==============
const $ = id => document.getElementById(id);
const num = id => {
  const v = $(id) ? $(id).value : '';
  if (v === '' || v === null || v === undefined) return null;
  const n = parseFloat(String(v).replace(',', '.'));
  return isNaN(n) ? null : n;
};
const txt = id => ($(id) ? $(id).value.trim() : '');
const brl = v => v == null ? '—' : 'R$ ' + Number(v).toLocaleString('pt-BR', {minimumFractionDigits:2, maximumFractionDigits:2});
const pct = v => v == null ? '—' : Number(v).toLocaleString('pt-BR', {minimumFractionDigits:1, maximumFractionDigits:2}) + '%';
const n2 = v => v == null ? '—' : Number(v).toLocaleString('pt-BR', {minimumFractionDigits:2, maximumFractionDigits:2});
const escHTML = s => String(s||'').replace(/[<>&"]/g, c => ({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]));

// ============== TABS ==============
document.querySelectorAll('.tab').forEach(t => {
  t.addEventListener('click', () => {
    const alvo = t.dataset.tab;
    document.querySelectorAll('.tab').forEach(x => x.classList.toggle('active', x === t));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.toggle('active', p.dataset.tab === alvo));
  });
});

// ============== TIPO DE ATIVO (alterna campos) ==============
function atualizarTipo() {
  const isFII = $('tipo').value === 'fii';
  document.querySelectorAll('.acao-only').forEach(e => e.classList.toggle('hidden', isFII));
  document.querySelectorAll('.fii-only').forEach(e => e.classList.toggle('hidden', !isFII));
}
$('tipo').addEventListener('change', atualizarTipo);

// ============== LIMPAR ==============
function limpar() {
  document.querySelectorAll('input, textarea').forEach(e => { e.value = ''; });
  $('tipo').value = 'acao';
  $('governanca').value = '';
  if ($('tipo_fii')) $('tipo_fii').value = '';
  if ($('indexador')) $('indexador').value = '';
  atualizarTipo();
  $('resultado').innerHTML = `<div class="placeholder">
    <div class="icon">📋</div>
    <div style="font-size:15px; margin-bottom:6px;">Formulário limpo. Preencha e clique em <strong>Gerar Análise</strong></div>
  </div>`;
}

// ============== PARSE HISTÓRICO DIVIDENDOS ==============
function parseHistoricoDiv(raw) {
  if (!raw) return [];
  const out = [];
  raw.split(/\n|;/).forEach(linha => {
    const l = linha.trim();
    if (!l) return;
    const m = l.match(/(\d{4})\s*[=:\-]\s*([0-9.,]+)/);
    if (m) {
      const ano = parseInt(m[1]);
      const val = parseFloat(m[2].replace(',', '.'));
      if (!isNaN(val) && val > 0) out.push({ano, val});
    }
  });
  out.sort((a,b) => a.ano - b.ano);
  return out;
}

function analisarHistoricoDiv(hist) {
  if (!hist.length) return null;
  const valores = hist.map(h => h.val);
  const media = valores.reduce((a,b)=>a+b, 0) / valores.length;
  const ultimos5 = hist.slice(-5); // últimos 5 registros (já ordenados por ano)
  const regularidade = ultimos5.length / 5;
  let crescimento = null;
  if (hist.length >= 2) {
    const prim = hist[0].val;
    const ult = hist[hist.length-1].val;
    const anos = hist[hist.length-1].ano - hist[0].ano;
    if (prim > 0 && anos > 0) {
      crescimento = (Math.pow(ult/prim, 1/anos) - 1) * 100;
    }
  }
  // Coeficiente de variação
  const variancia = valores.reduce((a,b) => a + Math.pow(b - media, 2), 0) / valores.length;
  const desvio = Math.sqrt(variancia);
  const cv = media > 0 ? (desvio / media) : 0;
  return { media, regularidade, crescimento, cv, anos: hist.length };
}

// ============== FÓRMULAS DE VALUATION ==============
function grahamPrice(lpa, vpa) {
  if (!lpa || !vpa || lpa <= 0 || vpa <= 0) return null;
  return Math.sqrt(22.5 * lpa * vpa);
}
function bazinPrice(divMedioAnual, taxa=0.06) {
  if (!divMedioAnual || divMedioAnual <= 0) return null;
  return divMedioAnual / taxa;
}
function gordonPrice(divAtual, g, r=0.12) {
  // Preço justo = D1 / (r - g), onde D1 = D0 × (1 + g)
  if (!divAtual || divAtual <= 0 || g == null || r <= g) return null;
  return (divAtual * (1 + g)) / (r - g);
}

// ============== SCORE ==============
// Peso total: 100 pts, distribuídos em pilares

function scoreAcao(d) {
  const crit = [];
  const pilares = {valor:0, rent:0, solidez:0, cres:0, div:0, gov:0, tim:0};
  const max = {valor:25, rent:20, solidez:15, cres:15, div:15, gov:5, tim:5};

  function add(cat, ind, desc, pts, pilar) {
    crit.push({cat, ind, desc, pts, pilar});
    pilares[pilar] = (pilares[pilar] || 0) + pts;
  }

  // ---------- VALOR (25 pts) ----------
  if (d.pl != null) {
    if (d.pl <= 0) add('Valor','P/L','negativo (prejuízo)',-6,'valor');
    else if (d.pl <= 8) add('Valor','P/L', d.pl.toFixed(1)+'x — muito barato',8,'valor');
    else if (d.pl <= 12) add('Valor','P/L', d.pl.toFixed(1)+'x — barato',6,'valor');
    else if (d.pl <= 15) add('Valor','P/L', d.pl.toFixed(1)+'x — justo',4,'valor');
    else if (d.pl <= 20) add('Valor','P/L', d.pl.toFixed(1)+'x — esticado',1,'valor');
    else add('Valor','P/L', d.pl.toFixed(1)+'x — caro',-3,'valor');
  }
  if (d.pvp != null) {
    if (d.pvp <= 0.66) add('Valor','P/VP', d.pvp.toFixed(2)+'x — subvalor. (Graham)',6,'valor');
    else if (d.pvp <= 1) add('Valor','P/VP', d.pvp.toFixed(2)+'x — abaixo do patrim.',4,'valor');
    else if (d.pvp <= 1.5) add('Valor','P/VP', d.pvp.toFixed(2)+'x — adequado',2,'valor');
    else if (d.pvp <= 2.5) add('Valor','P/VP', d.pvp.toFixed(2)+'x — prêmio',-1,'valor');
    else add('Valor','P/VP', d.pvp.toFixed(2)+'x — prêmio excessivo',-4,'valor');
  }
  if (d.pl != null && d.pvp != null && d.pl > 0) {
    const prod = d.pl * d.pvp;
    if (prod <= 22.5) add('Valor','Nº Graham', 'P/L×P/VP='+prod.toFixed(1)+' (≤22,5 ✓)',5,'valor');
    else add('Valor','Nº Graham','P/L×P/VP='+prod.toFixed(1)+' (>22,5)',-2,'valor');
  }
  if (d.ev_ebitda != null) {
    if (d.ev_ebitda <= 5) add('Valor','EV/EBITDA', d.ev_ebitda.toFixed(1)+'x — barato',4,'valor');
    else if (d.ev_ebitda <= 8) add('Valor','EV/EBITDA', d.ev_ebitda.toFixed(1)+'x — justo',2,'valor');
    else if (d.ev_ebitda <= 12) add('Valor','EV/EBITDA', d.ev_ebitda.toFixed(1)+'x — esticado',0,'valor');
    else add('Valor','EV/EBITDA', d.ev_ebitda.toFixed(1)+'x — caro',-2,'valor');
  }
  if (d.peg != null && d.peg > 0) {
    if (d.peg <= 1) add('Valor','PEG', d.peg.toFixed(2)+' — crescimento barato (Lynch)',4,'valor');
    else if (d.peg <= 1.5) add('Valor','PEG', d.peg.toFixed(2)+' — OK',2,'valor');
    else add('Valor','PEG', d.peg.toFixed(2)+' — caro p/ crescimento',-2,'valor');
  }

  // ---------- RENTABILIDADE (20 pts) ----------
  if (d.roe != null) {
    if (d.roe >= 20) add('Rent.','ROE', d.roe.toFixed(1)+'% — excelente',8,'rent');
    else if (d.roe >= 15) add('Rent.','ROE', d.roe.toFixed(1)+'% — ótimo (Buffett)',6,'rent');
    else if (d.roe >= 10) add('Rent.','ROE', d.roe.toFixed(1)+'% — adequado',3,'rent');
    else if (d.roe > 0) add('Rent.','ROE', d.roe.toFixed(1)+'% — baixo',0,'rent');
    else add('Rent.','ROE', d.roe.toFixed(1)+'% — destrói valor',-6,'rent');
  }
  if (d.roic != null) {
    if (d.roic >= 15) add('Rent.','ROIC', d.roic.toFixed(1)+'% — alta alocação',6,'rent');
    else if (d.roic >= 10) add('Rent.','ROIC', d.roic.toFixed(1)+'% — boa',3,'rent');
    else if (d.roic > 0) add('Rent.','ROIC', d.roic.toFixed(1)+'% — fraca',0,'rent');
    else add('Rent.','ROIC', d.roic.toFixed(1)+'% — destrói capital',-4,'rent');
  }
  if (d.m_liq != null) {
    if (d.m_liq >= 20) add('Rent.','Marg. Líq.', d.m_liq.toFixed(1)+'% — altíssima',4,'rent');
    else if (d.m_liq >= 10) add('Rent.','Marg. Líq.', d.m_liq.toFixed(1)+'% — boa',3,'rent');
    else if (d.m_liq >= 5) add('Rent.','Marg. Líq.', d.m_liq.toFixed(1)+'% — moderada',1,'rent');
    else if (d.m_liq > 0) add('Rent.','Marg. Líq.', d.m_liq.toFixed(1)+'% — apertada',-1,'rent');
    else add('Rent.','Marg. Líq.', d.m_liq.toFixed(1)+'% — prejuízo',-5,'rent');
  }
  if (d.m_ebitda != null) {
    if (d.m_ebitda >= 25) add('Rent.','Marg. EBITDA', d.m_ebitda.toFixed(1)+'% — alta',2,'rent');
    else if (d.m_ebitda >= 15) add('Rent.','Marg. EBITDA', d.m_ebitda.toFixed(1)+'% — boa',1,'rent');
    else if (d.m_ebitda > 0) add('Rent.','Marg. EBITDA', d.m_ebitda.toFixed(1)+'% — baixa',0,'rent');
  }

  // ---------- SOLIDEZ (15 pts) ----------
  if (d.div_ebitda != null) {
    if (d.div_ebitda < 0) add('Solidez','Dív/EBITDA','caixa líquido positivo',5,'solidez');
    else if (d.div_ebitda <= 1) add('Solidez','Dív/EBITDA', d.div_ebitda.toFixed(2)+'x — seguro',5,'solidez');
    else if (d.div_ebitda <= 2) add('Solidez','Dív/EBITDA', d.div_ebitda.toFixed(2)+'x — controlado',3,'solidez');
    else if (d.div_ebitda <= 3) add('Solidez','Dív/EBITDA', d.div_ebitda.toFixed(2)+'x — atenção',-1,'solidez');
    else add('Solidez','Dív/EBITDA', d.div_ebitda.toFixed(2)+'x — muito alavancada',-5,'solidez');
  }
  if (d.div_pl != null) {
    if (d.div_pl <= 0.3) add('Solidez','Dív/PL', d.div_pl.toFixed(2)+' — baixa',3,'solidez');
    else if (d.div_pl <= 0.6) add('Solidez','Dív/PL', d.div_pl.toFixed(2)+' — moderada',2,'solidez');
    else if (d.div_pl <= 1) add('Solidez','Dív/PL', d.div_pl.toFixed(2)+' — elevada',0,'solidez');
    else add('Solidez','Dív/PL', d.div_pl.toFixed(2)+' — alta',-3,'solidez');
  }
  if (d.cob_juros != null) {
    if (d.cob_juros >= 5) add('Solidez','Cob. Juros', d.cob_juros.toFixed(1)+'x — tranquila',3,'solidez');
    else if (d.cob_juros >= 2) add('Solidez','Cob. Juros', d.cob_juros.toFixed(1)+'x — OK',1,'solidez');
    else add('Solidez','Cob. Juros', d.cob_juros.toFixed(1)+'x — apertada',-4,'solidez');
  }
  if (d.liq_corr != null) {
    if (d.liq_corr >= 1.5) add('Solidez','Liq. Corr.', d.liq_corr.toFixed(2)+' — confortável',2,'solidez');
    else if (d.liq_corr >= 1) add('Solidez','Liq. Corr.', d.liq_corr.toFixed(2)+' — adequada',1,'solidez');
    else add('Solidez','Liq. Corr.', d.liq_corr.toFixed(2)+' — insuficiente',-3,'solidez');
  }
  if (d.caixa_dcp != null) {
    if (d.caixa_dcp >= 1) add('Solidez','Caixa/Dív CP', d.caixa_dcp.toFixed(2)+'x — cobre tudo',2,'solidez');
    else add('Solidez','Caixa/Dív CP', d.caixa_dcp.toFixed(2)+'x — insuficiente',-1,'solidez');
  }

  // ---------- CRESCIMENTO (15 pts) ----------
  if (d.cagr_rec != null) {
    if (d.cagr_rec >= 15) add('Cresc.','CAGR Receita', '+'+d.cagr_rec.toFixed(1)+'% — forte',5,'cres');
    else if (d.cagr_rec >= 8) add('Cresc.','CAGR Receita','+'+d.cagr_rec.toFixed(1)+'% — bom',3,'cres');
    else if (d.cagr_rec >= 3) add('Cresc.','CAGR Receita','+'+d.cagr_rec.toFixed(1)+'% — moderado',1,'cres');
    else if (d.cagr_rec >= 0) add('Cresc.','CAGR Receita','+'+d.cagr_rec.toFixed(1)+'% — estagnado',0,'cres');
    else add('Cresc.','CAGR Receita', d.cagr_rec.toFixed(1)+'% — encolhendo',-4,'cres');
  }
  if (d.cagr_lucro != null) {
    if (d.cagr_lucro >= 15) add('Cresc.','CAGR Lucro','+'+d.cagr_lucro.toFixed(1)+'% — forte',5,'cres');
    else if (d.cagr_lucro >= 8) add('Cresc.','CAGR Lucro','+'+d.cagr_lucro.toFixed(1)+'% — bom',3,'cres');
    else if (d.cagr_lucro >= 0) add('Cresc.','CAGR Lucro','+'+d.cagr_lucro.toFixed(1)+'% — fraco',0,'cres');
    else add('Cresc.','CAGR Lucro', d.cagr_lucro.toFixed(1)+'% — deteriorando',-4,'cres');
  }
  if (d.cagr_ebitda != null) {
    if (d.cagr_ebitda >= 10) add('Cresc.','CAGR EBITDA','+'+d.cagr_ebitda.toFixed(1)+'% — operacional forte',3,'cres');
    else if (d.cagr_ebitda >= 0) add('Cresc.','CAGR EBITDA','+'+d.cagr_ebitda.toFixed(1)+'% — OK',1,'cres');
    else add('Cresc.','CAGR EBITDA', d.cagr_ebitda.toFixed(1)+'% — operação piorando',-3,'cres');
  }
  if (d.cres_futuro != null) {
    if (d.cres_futuro >= 10) add('Cresc.','Projeção','+'+d.cres_futuro.toFixed(1)+'% esperado — forte',2,'cres');
    else if (d.cres_futuro >= 3) add('Cresc.','Projeção','+'+d.cres_futuro.toFixed(1)+'% esperado — moderado',1,'cres');
  }

  // ---------- DIVIDENDOS (15 pts) ----------
  if (d.dy != null) {
    if (d.dy >= 10) add('Div.','DY 12m', d.dy.toFixed(2)+'% — altíssimo',6,'div');
    else if (d.dy >= 6) add('Div.','DY 12m', d.dy.toFixed(2)+'% — ótimo (Bazin)',5,'div');
    else if (d.dy >= 4) add('Div.','DY 12m', d.dy.toFixed(2)+'% — moderado',2,'div');
    else if (d.dy > 0) add('Div.','DY 12m', d.dy.toFixed(2)+'% — baixo',0,'div');
    else add('Div.','DY 12m', '0% — não paga',-3,'div');
  }
  if (d.dy_5a != null) {
    if (d.dy_5a >= 6) add('Div.','DY médio 5a', d.dy_5a.toFixed(2)+'% — consistente',3,'div');
    else if (d.dy_5a >= 4) add('Div.','DY médio 5a', d.dy_5a.toFixed(2)+'% — OK',1,'div');
  }
  if (d.payout != null) {
    if (d.payout > 100) add('Div.','Payout', d.payout.toFixed(0)+'% — insustentável',-4,'div');
    else if (d.payout >= 40 && d.payout <= 80) add('Div.','Payout', d.payout.toFixed(0)+'% — equilibrado',2,'div');
    else if (d.payout > 80) add('Div.','Payout', d.payout.toFixed(0)+'% — muito alto',-1,'div');
    else if (d.payout > 0) add('Div.','Payout', d.payout.toFixed(0)+'% — reinvestindo',1,'div');
  }
  if (d.anos_div != null) {
    if (d.anos_div >= 10) add('Div.','Anos pagando', d.anos_div+' anos consecutivos',3,'div');
    else if (d.anos_div >= 5) add('Div.','Anos pagando', d.anos_div+' anos',2,'div');
    else if (d.anos_div >= 3) add('Div.','Anos pagando', d.anos_div+' anos',1,'div');
  }
  if (d.cagr_div != null) {
    if (d.cagr_div >= 10) add('Div.','CAGR Div.','+'+d.cagr_div.toFixed(1)+'% — crescendo forte',3,'div');
    else if (d.cagr_div >= 0) add('Div.','CAGR Div.','+'+d.cagr_div.toFixed(1)+'% — estável',1,'div');
    else add('Div.','CAGR Div.', d.cagr_div.toFixed(1)+'% — caindo',-3,'div');
  }
  if (d.histObj) {
    if (d.histObj.regularidade >= 0.8) add('Div.','Regularidade', (d.histObj.regularidade*5).toFixed(0)+'/5 anos',2,'div');
    else if (d.histObj.anos >= 3) add('Div.','Regularidade','irregular',-1,'div');
  }

  // ---------- GOVERNANÇA (5 pts) ----------
  const gov = d.governanca;
  if (gov === 'nm') add('Gov.','Segmento','Novo Mercado — ótimo',4,'gov');
  else if (gov === 'n2') add('Gov.','Segmento','Nível 2 — bom',3,'gov');
  else if (gov === 'n1') add('Gov.','Segmento','Nível 1 — ok',2,'gov');
  else if (gov === 'tradicional') add('Gov.','Segmento','Tradicional — menor proteção',-1,'gov');
  else if (gov === 'bdr') add('Gov.','Segmento','BDR (empresa no exterior)',0,'gov');

  if (d.tag_along != null) {
    if (d.tag_along >= 100) add('Gov.','Tag Along','100% — proteção total',2,'gov');
    else if (d.tag_along >= 80) add('Gov.','Tag Along', d.tag_along+'% — adequado',1,'gov');
    else if (d.tag_along > 0) add('Gov.','Tag Along', d.tag_along+'% — fraco',-1,'gov');
  }
  if (d.free_float != null) {
    if (d.free_float >= 25) add('Gov.','Free Float', d.free_float+'% — boa liquidez',1,'gov');
    else if (d.free_float < 15) add('Gov.','Free Float', d.free_float+'% — baixo',-1,'gov');
  }
  if (d.anos_mercado != null && d.anos_mercado >= 10) {
    add('Gov.','Track Record', d.anos_mercado+'+ anos em bolsa',1,'gov');
  }

  // ---------- TIMING (5 pts) ----------
  if (d.hi52 && d.price) {
    const phi = (d.price - d.hi52) / d.hi52 * 100;
    if (phi <= -30) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — muito abaixo',5,'tim');
    else if (phi <= -20) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — boa assimetria',3,'tim');
    else if (phi <= -10) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — razoável',2,'tim');
    else if (phi <= -3) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — perto do topo',0,'tim');
    else add('Timing','vs Máx 52s', phi.toFixed(1)+'% — no/acima do topo',-3,'tim');
  }

  Object.keys(max).forEach(k => { if ((pilares[k] || 0) > max[k]) pilares[k] = max[k]; });
  return {crit, pilares, max};
}

function scoreFII(d) {
  const crit = [];
  const pilares = {valor:0, renda:0, portfolio:0, gestao:0, diversif:0, tim:0, cons:0};
  const max = {valor:20, renda:25, portfolio:20, gestao:10, diversif:15, tim:5, cons:5};

  function add(cat, ind, desc, pts, pilar) {
    crit.push({cat, ind, desc, pts, pilar});
    pilares[pilar] = (pilares[pilar] || 0) + pts;
  }

  // ---------- VALOR (20 pts) ----------
  if (d.pvp != null) {
    if (d.pvp <= 0.80) add('Valor','P/VP', d.pvp.toFixed(2)+'x — grande desconto',12,'valor');
    else if (d.pvp <= 0.90) add('Valor','P/VP', d.pvp.toFixed(2)+'x — descontado',10,'valor');
    else if (d.pvp <= 1.00) add('Valor','P/VP', d.pvp.toFixed(2)+'x — abaixo do VP',7,'valor');
    else if (d.pvp <= 1.05) add('Valor','P/VP', d.pvp.toFixed(2)+'x — no VP',4,'valor');
    else if (d.pvp <= 1.15) add('Valor','P/VP', d.pvp.toFixed(2)+'x — leve ágio',1,'valor');
    else add('Valor','P/VP', d.pvp.toFixed(2)+'x — ágio excessivo',-5,'valor');
  }
  if (d.cap_rate != null) {
    if (d.cap_rate >= 9) add('Valor','Cap Rate', d.cap_rate.toFixed(1)+'% — muito bom',5,'valor');
    else if (d.cap_rate >= 7) add('Valor','Cap Rate', d.cap_rate.toFixed(1)+'% — adequado',3,'valor');
    else if (d.cap_rate >= 5) add('Valor','Cap Rate', d.cap_rate.toFixed(1)+'% — apertado',0,'valor');
    else add('Valor','Cap Rate', d.cap_rate.toFixed(1)+'% — insuficiente',-2,'valor');
  }

  // ---------- RENDA (25 pts) ----------
  if (d.dy != null) {
    if (d.dy >= 12) add('Renda','DY 12m', d.dy.toFixed(2)+'% — altíssimo (atenção: sustentabilidade duvidosa)', 8,'renda');
    else if (d.dy >= 9) add('Renda','DY 12m', d.dy.toFixed(2)+'% — ótimo',12,'renda');
    else if (d.dy >= 7) add('Renda','DY 12m', d.dy.toFixed(2)+'% — bom',8,'renda');
    else if (d.dy >= 5) add('Renda','DY 12m', d.dy.toFixed(2)+'% — moderado',3,'renda');
    else add('Renda','DY 12m', d.dy.toFixed(2)+'% — baixo',-5,'renda');
  }
  if (d.dy_5a != null) {
    if (d.dy_5a >= 8) add('Renda','DY 5a méd.', d.dy_5a.toFixed(2)+'% — histórico forte',5,'renda');
    else if (d.dy_5a >= 6) add('Renda','DY 5a méd.', d.dy_5a.toFixed(2)+'% — OK',3,'renda');
    else add('Renda','DY 5a méd.', d.dy_5a.toFixed(2)+'% — fraco',-2,'renda');
  }
  if (d.meses_rend_fii != null) {
    if (d.meses_rend_fii >= 60) add('Renda','Track','≥5 anos pagando mensal',5,'renda');
    else if (d.meses_rend_fii >= 36) add('Renda','Track','≥3 anos pagando mensal',3,'renda');
    else if (d.meses_rend_fii >= 12) add('Renda','Track','≥1 ano',1,'renda');
    else add('Renda','Track','<1 ano — pouco histórico',-2,'renda');
  }
  if (d.histObj) {
    if (d.histObj.cv <= 0.1) add('Renda','Volatilidade div.','CV baixo — rendimento estável',3,'renda');
    else if (d.histObj.cv <= 0.25) add('Renda','Volatilidade div.','CV moderado',1,'renda');
    else add('Renda','Volatilidade div.','CV alto — rendimento oscila',-3,'renda');
  }

  // ---------- PORTFÓLIO (20 pts) ----------
  const ehPapel = (d.tipo_fii && d.tipo_fii.startsWith('papel')) || (d.perc_cri && d.perc_cri >= 50);

  if (!ehPapel) {
    // Tijolo
    if (d.vac_fisica != null) {
      if (d.vac_fisica <= 3) add('Portfólio','Vacância física', d.vac_fisica.toFixed(1)+'% — excelente ocupação',6,'portfolio');
      else if (d.vac_fisica <= 7) add('Portfólio','Vacância física', d.vac_fisica.toFixed(1)+'% — saudável',4,'portfolio');
      else if (d.vac_fisica <= 12) add('Portfólio','Vacância física', d.vac_fisica.toFixed(1)+'% — moderada',1,'portfolio');
      else if (d.vac_fisica <= 20) add('Portfólio','Vacância física', d.vac_fisica.toFixed(1)+'% — alta',-3,'portfolio');
      else add('Portfólio','Vacância física', d.vac_fisica.toFixed(1)+'% — crítica',-6,'portfolio');
    }
    if (d.inadim_fii != null) {
      if (d.inadim_fii <= 2) add('Portfólio','Inadimplência', d.inadim_fii.toFixed(1)+'% — baixa',4,'portfolio');
      else if (d.inadim_fii <= 5) add('Portfólio','Inadimplência', d.inadim_fii.toFixed(1)+'% — moderada',1,'portfolio');
      else add('Portfólio','Inadimplência', d.inadim_fii.toFixed(1)+'% — alta',-5,'portfolio');
    }
    if (d.perc_atipico != null) {
      if (d.perc_atipico >= 60) add('Portfólio','Contratos atípicos', d.perc_atipico.toFixed(0)+'% — receita previsível',4,'portfolio');
      else if (d.perc_atipico >= 30) add('Portfólio','Contratos atípicos', d.perc_atipico.toFixed(0)+'% — misto',2,'portfolio');
      else add('Portfólio','Contratos típicos','exposição alta a renovações',0,'portfolio');
    }
    if (d.prazo_contr != null) {
      if (d.prazo_contr >= 7) add('Portfólio','Prazo médio', d.prazo_contr+' anos — longo',3,'portfolio');
      else if (d.prazo_contr >= 4) add('Portfólio','Prazo médio', d.prazo_contr+' anos — adequado',1,'portfolio');
      else add('Portfólio','Prazo médio', d.prazo_contr+' anos — curto',-2,'portfolio');
    }
  } else {
    // Papel
    if (d.ltv != null) {
      if (d.ltv <= 50) add('Portfólio','LTV', d.ltv.toFixed(0)+'% — garantia forte',6,'portfolio');
      else if (d.ltv <= 65) add('Portfólio','LTV', d.ltv.toFixed(0)+'% — adequado',3,'portfolio');
      else if (d.ltv <= 80) add('Portfólio','LTV', d.ltv.toFixed(0)+'% — apertado',-2,'portfolio');
      else add('Portfólio','LTV', d.ltv.toFixed(0)+'% — arriscado',-5,'portfolio');
    }
    if (d.indexador === 'ipca') add('Portfólio','Indexação','IPCA+ (proteção inflação)',5,'portfolio');
    else if (d.indexador === 'cdi') add('Portfólio','Indexação','CDI+ (pós-fixado)',4,'portfolio');
    else if (d.indexador === 'misto') add('Portfólio','Indexação','misto (IPCA+CDI)',4,'portfolio');
    else if (d.indexador === 'igpm') add('Portfólio','Indexação','IGP-M+ (volátil)',2,'portfolio');
    if (d.inadim_fii != null) {
      if (d.inadim_fii <= 1) add('Portfólio','Inadimp. CRI', d.inadim_fii.toFixed(1)+'% — baixa',3,'portfolio');
      else if (d.inadim_fii <= 3) add('Portfólio','Inadimp. CRI', d.inadim_fii.toFixed(1)+'% — moderada',0,'portfolio');
      else add('Portfólio','Inadimp. CRI', d.inadim_fii.toFixed(1)+'% — elevada',-5,'portfolio');
    }
  }

  // ---------- GESTÃO (10 pts) ----------
  if (d.taxa_adm != null) {
    if (d.taxa_adm <= 0.5) add('Gestão','Tx Adm.', d.taxa_adm.toFixed(2)+'% — baixíssima',5,'gestao');
    else if (d.taxa_adm <= 1) add('Gestão','Tx Adm.', d.taxa_adm.toFixed(2)+'% — justa',4,'gestao');
    else if (d.taxa_adm <= 1.3) add('Gestão','Tx Adm.', d.taxa_adm.toFixed(2)+'% — elevada',1,'gestao');
    else add('Gestão','Tx Adm.', d.taxa_adm.toFixed(2)+'% — cara',-3,'gestao');
  }
  if (d.taxa_gestao != null && d.taxa_gestao > 0) {
    if (d.taxa_gestao <= 0.3) add('Gestão','Tx Gestão', d.taxa_gestao.toFixed(2)+'% — OK',1,'gestao');
    else if (d.taxa_gestao > 0.5) add('Gestão','Tx Gestão', d.taxa_gestao.toFixed(2)+'% — alta',-1,'gestao');
  }
  if (d.gestora) add('Gestão','Gestora', d.gestora+' (informada)',2,'gestao');

  // ---------- DIVERSIFICAÇÃO (15 pts) ----------
  if (d.n_imoveis != null && !ehPapel) {
    if (d.n_imoveis >= 15) add('Diversif.','Imóveis', d.n_imoveis+' — diversificação forte',5,'diversif');
    else if (d.n_imoveis >= 8) add('Diversif.','Imóveis', d.n_imoveis+' — adequada',3,'diversif');
    else if (d.n_imoveis >= 3) add('Diversif.','Imóveis', d.n_imoveis+' — limitada',0,'diversif');
    else add('Diversif.','Imóveis', d.n_imoveis+' — concentrada',-5,'diversif');
  }
  if (d.n_inquilinos != null && !ehPapel) {
    if (d.n_inquilinos >= 30) add('Diversif.','Inquilinos', d.n_inquilinos+' — pulverizado',4,'diversif');
    else if (d.n_inquilinos >= 10) add('Diversif.','Inquilinos', d.n_inquilinos+' — adequado',2,'diversif');
    else if (d.n_inquilinos >= 3) add('Diversif.','Inquilinos', d.n_inquilinos+' — concentrado',-1,'diversif');
    else add('Diversif.','Inquilinos','mono-inquilino — risco alto',-4,'diversif');
  }
  if (d.maior_inquilino != null && !ehPapel) {
    if (d.maior_inquilino <= 15) add('Diversif.','Maior inq.', d.maior_inquilino.toFixed(0)+'% — pulverizado',3,'diversif');
    else if (d.maior_inquilino <= 30) add('Diversif.','Maior inq.', d.maior_inquilino.toFixed(0)+'% — moderado',1,'diversif');
    else if (d.maior_inquilino <= 50) add('Diversif.','Maior inq.', d.maior_inquilino.toFixed(0)+'% — concentrado',-3,'diversif');
    else add('Diversif.','Maior inq.', d.maior_inquilino.toFixed(0)+'% — risco extremo',-6,'diversif');
  }
  if (d.cotistas != null) {
    if (d.cotistas >= 100000) add('Diversif.','Cotistas', Math.round(d.cotistas/1000)+'k — fundo popular',2,'diversif');
    else if (d.cotistas >= 10000) add('Diversif.','Cotistas', Math.round(d.cotistas/1000)+'k — adequado',1,'diversif');
    else if (d.cotistas < 1000) add('Diversif.','Cotistas','baixa base — risco iliquidez',-2,'diversif');
  }
  if (d.volume != null) {
    if (d.volume >= 5) add('Diversif.','Liquidez','R$'+d.volume.toFixed(0)+'M/dia — líquido',1,'diversif');
    else if (d.volume < 0.5) add('Diversif.','Liquidez','R$'+d.volume.toFixed(1)+'M/dia — iliquidez',-3,'diversif');
  }

  // ---------- TIMING (5 pts) ----------
  if (d.hi52 && d.price) {
    const phi = (d.price - d.hi52) / d.hi52 * 100;
    if (phi <= -20) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — excelente entrada',5,'tim');
    else if (phi <= -10) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — razoável',3,'tim');
    else if (phi <= -3) add('Timing','vs Máx 52s', phi.toFixed(1)+'% — perto do topo',0,'tim');
    else add('Timing','vs Máx 52s', phi.toFixed(1)+'% — no topo',-3,'tim');
  }

  // ---------- CONSISTÊNCIA (5 pts) ----------
  if (d.cres_rend_fii != null) {
    if (d.cres_rend_fii >= 5) add('Cons.','Cresc. Rend.','+'+d.cres_rend_fii.toFixed(1)+'% a.a.',3,'cons');
    else if (d.cres_rend_fii >= 0) add('Cons.','Cresc. Rend.','+'+d.cres_rend_fii.toFixed(1)+'% — estável',2,'cons');
    else add('Cons.','Cresc. Rend.', d.cres_rend_fii.toFixed(1)+'% — encolhendo',-3,'cons');
  }
  if (d.cagr_patrim_fii != null && d.cagr_patrim_fii >= 5) {
    add('Cons.','Cresc. Patrim.','+'+d.cagr_patrim_fii.toFixed(1)+'% — crescendo',2,'cons');
  }

  Object.keys(max).forEach(k => { if ((pilares[k] || 0) > max[k]) pilares[k] = max[k]; });
  return {crit, pilares, max};
}

// ============== DIAGNÓSTICO QUALITATIVO ==============
function gerarPontos(d, critInfo, alvos, isFII) {
  const fortes = [];
  const alertas = [];
  const atencao = [];

  // Pontos fortes: critérios com +3 ou mais pts
  critInfo.crit.forEach(c => {
    if (c.pts >= 4) fortes.push(`<strong>${c.ind}:</strong> ${c.desc} <span class="badge good">+${c.pts}</span>`);
    else if (c.pts <= -3) alertas.push(`<strong>${c.ind}:</strong> ${c.desc} <span class="badge bad">${c.pts}</span>`);
  });

  // Análises qualitativas adicionais
  if (!isFII) {
    // Checar consistência ROE x P/VP (Buffett)
    if (d.roe != null && d.pvp != null && d.roe >= 15 && d.pvp <= 1.5) {
      fortes.push(`<strong>Combo Buffett:</strong> ROE alto (${d.roe}%) com P/VP adequado (${d.pvp}x) — qualidade a preço justo.`);
    }
    if (d.roe != null && d.pvp != null && d.roe < 8 && d.pvp > 1.5) {
      alertas.push(`<strong>Armadilha de valor:</strong> P/VP alto (${d.pvp}x) com ROE baixo (${d.roe}%) — você paga caro por pouco retorno.`);
    }
    // Dívida + margem
    if (d.div_ebitda != null && d.m_liq != null && d.div_ebitda > 3 && d.m_liq < 5) {
      alertas.push(`<strong>Combinação perigosa:</strong> dívida alta (Dív/EBITDA ${d.div_ebitda}x) e margem apertada (${d.m_liq}%) — pouca folga para juros.`);
    }
    // ROIC > WACC (aproximação: ROIC > 10% é sinal de criação de valor)
    if (d.roic != null && d.roic >= 12) {
      fortes.push(`<strong>Cria valor:</strong> ROIC de ${d.roic}% supera custo de capital típico (~10%) — alocação eficiente.`);
    }
    // Payout + dívida
    if (d.payout != null && d.payout > 90 && d.div_ebitda != null && d.div_ebitda > 2) {
      atencao.push(`Payout muito alto (${d.payout}%) com dívida já elevada — distribuição pode ser revisada.`);
    }
    // Crescimento sem rentabilidade
    if (d.cagr_rec != null && d.cagr_rec >= 10 && d.roe != null && d.roe < 10) {
      atencao.push(`Crescimento de receita forte (+${d.cagr_rec}%) mas ROE baixo (${d.roe}%) — crescimento pouco lucrativo.`);
    }
    // Governança fraca
    if (d.governanca === 'tradicional') {
      atencao.push(`Segmento tradicional da B3 — menor proteção ao minoritário. Avalie estrutura acionária.`);
    }
    if (d.tag_along != null && d.tag_along < 80) {
      atencao.push(`Tag along abaixo de 80% — em oferta de compra controladora, você pode receber muito menos.`);
    }
  } else {
    // FII específico
    if (d.pvp != null && d.pvp <= 0.85 && d.dy != null && d.dy >= 9) {
      fortes.push(`<strong>Oportunidade rara:</strong> P/VP descontado (${d.pvp}x) com DY alto (${d.dy}%) — combinação atrativa.`);
    }
    if (d.pvp != null && d.pvp > 1.1 && d.dy != null && d.dy < 7) {
      alertas.push(`<strong>Caro e pouco rentável:</strong> P/VP ${d.pvp}x com DY apenas ${d.dy}% — entrada desvantajosa.`);
    }
    if (d.vac_fisica != null && d.vac_fisica > 15 && d.dy != null && d.dy >= 10) {
      atencao.push(`DY alto (${d.dy}%) pode ser insustentável — vacância de ${d.vac_fisica}% pressiona rendimentos futuros.`);
    }
    if (d.taxa_adm != null && d.taxa_adm > 1.3) {
      atencao.push(`Taxa de administração de ${d.taxa_adm}% é cara — consome parte relevante do retorno ao cotista.`);
    }
    if (d.maior_inquilino != null && d.maior_inquilino >= 50) {
      alertas.push(`<strong>Risco de concentração:</strong> maior inquilino representa ${d.maior_inquilino}% — saída dele pode derrubar o fundo.`);
    }
    if (d.perc_atipico != null && d.perc_atipico >= 70) {
      fortes.push(`<strong>Receita blindada:</strong> ${d.perc_atipico}% dos contratos são atípicos — fluxo previsível por anos.`);
    }
  }

  // Histórico de dividendos
  if (d.histObj) {
    if (d.histObj.regularidade >= 0.8 && d.histObj.anos >= 4) {
      fortes.push(`<strong>Histórico consistente:</strong> pagou proventos em ${Math.round(d.histObj.regularidade*5)}/5 dos últimos anos.`);
    }
    if (d.histObj.crescimento !== null && d.histObj.crescimento >= 8) {
      fortes.push(`<strong>Proventos crescentes:</strong> +${d.histObj.crescimento.toFixed(1)}% a.a. nos últimos anos.`);
    }
    if (d.histObj.crescimento !== null && d.histObj.crescimento < -5) {
      alertas.push(`<strong>Proventos em queda:</strong> ${d.histObj.crescimento.toFixed(1)}% a.a. — tendência negativa.`);
    }
  }

  // Preço
  if (alvos.status === 'BARGANHA') {
    fortes.push(`<strong>Preço atrativo:</strong> ${alvos.status_desc}`);
  } else if (alvos.status === 'SOBREVALORIZADO') {
    alertas.push(`<strong>Preço esticado:</strong> ${alvos.status_desc}`);
  }

  // Se não teve nada
  if (!fortes.length) fortes.push('Nenhum destaque quantitativo forte com os dados informados.');
  if (!alertas.length) alertas.push('Nenhum sinal crítico identificado com os dados informados.');

  return {fortes: fortes.slice(0, 10), alertas: alertas.slice(0, 10), atencao};
}

// ============== PREÇOS ALVO ==============
function calcularZonasPreco(price, pGraham, pBazin, vpa, isFII, lo52, pGordon) {
  if (!price || price <= 0) return null;
  const candidatos = [];
  if (pGraham && pGraham > price*0.2 && pGraham < price*3) candidatos.push(pGraham);
  if (pBazin && pBazin > price*0.2 && pBazin < price*3) candidatos.push(pBazin);
  if (pGordon && pGordon > price*0.2 && pGordon < price*3) candidatos.push(pGordon);
  if (isFII && vpa && vpa > price*0.2 && vpa < price*3) candidatos.push(vpa);

  let pJusto;
  if (candidatos.length) {
    pJusto = candidatos.reduce((a,b)=>a+b,0) / candidatos.length;
  } else if (lo52) {
    pJusto = lo52 * 1.10;
  } else {
    return null; // sem modelos suficientes — não exibe zonas enganosas
  }

  const ideal = pJusto * 0.75;
  const razoavel = pJusto * 0.90;
  const justo = pJusto;
  const caro = pJusto * 1.20;

  let status, status_desc, status_cls;
  if (price <= ideal) {
    status = 'BARGANHA';
    status_desc = `${brl(price)} está na zona de compra ideal — potencial de ${((pJusto/price - 1)*100).toFixed(0)}% até o justo.`;
    status_cls = 'v-buy';
  } else if (price <= razoavel) {
    status = 'OPORTUNIDADE';
    status_desc = `${brl(price)} está em zona razoável de entrada.`;
    status_cls = 'v-buy';
  } else if (price <= caro) {
    status = 'JUSTO';
    status_desc = `${brl(price)} está próximo do valor justo — aguardar melhor entrada.`;
    status_cls = 'v-hold';
  } else {
    status = 'SOBREVALORIZADO';
    status_desc = `${brl(price)} está ${((price/pJusto - 1)*100).toFixed(0)}% acima do valor justo estimado.`;
    status_cls = 'v-sell';
  }

  return { ideal, razoavel, justo, caro, status, status_desc, status_cls };
}

// ============== VEREDICTO ==============
function veredicto(score, isFII) {
  if (score >= 75) return {label:'COMPRA FORTE', cls:'v-buy', desc:'Ativo com fundamentos sólidos e preço/risco favoráveis.'};
  if (score >= 60) return {label:'COMPRA', cls:'v-buy', desc:'Fundamentos bons — merece posição na carteira.'};
  if (score >= 45) return {label:'MANTER / OBSERVAR', cls:'v-hold', desc:'Qualidade intermediária — aguardar melhor entrada ou mais dados.'};
  if (score >= 30) return {label:'CAUTELA', cls:'v-wait', desc:'Fundamentos fracos — evitar ou reduzir exposição.'};
  return {label:'EVITAR', cls:'v-sell', desc:'Alto risco ou fundamentos deteriorados.'};
}

// ============== RISCO ==============
function calcularRisco(d, isFII) {
  let pts = 0; const fatores = [];
  if (d.hi52 && d.lo52 && d.hi52 > d.lo52) {
    const amp = (d.hi52 - d.lo52) / d.lo52 * 100;
    if (amp > 80) { pts += 3; fatores.push(`Volatilidade extrema (amp. 52s: ${amp.toFixed(0)}%)`); }
    else if (amp > 50) { pts += 2; fatores.push(`Volatilidade alta (amp. 52s: ${amp.toFixed(0)}%)`); }
    else if (amp > 30) pts += 1;
  }
  if (!isFII) {
    if (d.div_ebitda != null && d.div_ebitda > 3) { pts += 2; fatores.push('Alavancagem elevada'); }
    if (d.m_liq != null && d.m_liq < 3) { pts += 2; fatores.push('Margens apertadas'); }
    if (d.beta != null && d.beta > 1.3) { pts += 1; fatores.push(`Beta alto (${d.beta})`); }
    if (d.pl != null && d.pl <= 0) { pts += 3; fatores.push('Empresa em prejuízo'); }
  } else {
    if (d.vac_fisica != null && d.vac_fisica > 15) { pts += 2; fatores.push('Vacância alta'); }
    if (d.maior_inquilino != null && d.maior_inquilino > 40) { pts += 2; fatores.push('Concentração de inquilinos'); }
    if (d.inadim_fii != null && d.inadim_fii > 5) { pts += 2; fatores.push('Inadimplência relevante'); }
    if (d.n_imoveis != null && d.n_imoveis <= 2) { pts += 2; fatores.push('Pouca diversificação de ativos'); }
  }
  if (d.histObj && d.histObj.regularidade < 0.5 && d.histObj.anos > 0) {
    pts += 1; fatores.push('Dividendos irregulares');
  }
  if (d.volume != null && d.volume < 1) { pts += 1; fatores.push('Baixa liquidez'); }

  let nivel, cls;
  if (pts >= 6) { nivel = 'ALTO'; cls = 'bad'; }
  else if (pts >= 3) { nivel = 'MÉDIO'; cls = 'warn'; }
  else { nivel = 'BAIXO'; cls = 'good'; }

  return { nivel, cls, fatores, pts };
}

// ============== CONFIANÇA DA ANÁLISE ==============
function nivelConfianca(d, isFII) {
  const essenciais = [d.price, d.pvp, d.dy];
  const extras = isFII
    ? [d.vac_fisica, d.n_imoveis, d.taxa_adm, d.maior_inquilino, d.hi52]
    : [d.pl, d.roe, d.m_liq, d.div_ebitda, d.cagr_rec, d.hi52, d.roic];
  const essPreenchidos = essenciais.filter(x => x != null).length;
  const exPreenchidos = extras.filter(x => x != null).length;
  const total = essenciais.length + extras.length;
  const preenchidos = essPreenchidos + exPreenchidos;
  const frac = preenchidos / total;
  if (frac >= 0.8) return {nivel: 'Alta', cls:'good', perc: Math.round(frac*100)};
  if (frac >= 0.5) return {nivel: 'Média', cls:'warn', perc: Math.round(frac*100)};
  return {nivel: 'Baixa', cls:'bad', perc: Math.round(frac*100)};
}

// ============== MONTA DADOS ==============
function coletar() {
  const tipo = $('tipo').value;
  const isFII = tipo === 'fii';
  const ticker = (txt('ticker') || '').toUpperCase();
  const empresa = txt('empresa') || ticker;

  const price = num('preco');
  let pvp = num('pvp'), pl = num('pl');
  const vpa = num('vpa'), lpa = num('lpa');

  // Auto-calcula se faltar
  if (pvp == null && price && vpa && vpa > 0) pvp = price / vpa;
  if (pl == null && price && lpa && lpa > 0 && !isFII) pl = price / lpa;

  // Histórico de dividendos
  const hist = parseHistoricoDiv(txt('hist_div'));
  const histObj = analisarHistoricoDiv(hist);

  return {
    tipo, isFII, ticker, empresa,
    setor: txt('setor'), subsetor: txt('subsetor'),
    governanca: txt('governanca'), tag_along: num('tag_along'),
    anos_mercado: num('anos_mercado'),
    data_base: txt('data_base'),

    price, market_cap: num('market_cap'),
    hi52: num('hi52'), lo52: num('lo52'),
    volume: num('volume'), beta: num('beta'),
    free_float: num('free_float'), qtd_acoes: num('qtd_acoes'),
    qtd_cotas: num('qtd_cotas'), cotistas: num('cotistas'),

    vpa, lpa, pvp, pl,
    ev_ebitda: num('ev_ebitda'), p_ebitda: num('p_ebitda'),
    p_sales: num('p_sales'), peg: num('peg'),
    pl_fundo: num('pl_fundo'),

    roe: num('roe'), roic: num('roic'), roa: num('roa'),
    m_bruta: num('m_bruta'), m_ebitda: num('m_ebitda'), m_liq: num('m_liq'),
    giro_ativo: num('giro_ativo'),

    div_ebitda: num('div_ebitda'), div_pl: num('div_pl'),
    cob_juros: num('cob_juros'), caixa_dcp: num('caixa_dcp'),
    liq_corr: num('liq_corr'), liq_seca: num('liq_seca'),
    alavancagem_fii: num('alavancagem_fii'), caixa_fii: num('caixa_fii'),

    cagr_rec: num('cagr_rec'), cagr_ebitda: num('cagr_ebitda'),
    cagr_lucro: num('cagr_lucro'), cagr_pl: num('cagr_pl'),
    cres_futuro: num('cres_futuro'),
    cagr_patrim_fii: num('cagr_patrim_fii'), cres_rend_fii: num('cres_rend_fii'),

    dy: num('dy'), dy_5a: num('dy_5a'),
    payout: num('payout'), anos_div: num('anos_div'),
    cagr_div: num('cagr_div'),
    ult_rend_fii: num('ult_rend_fii'), meses_rend_fii: num('meses_rend_fii'),
    hist, histObj,

    tipo_fii: txt('tipo_fii'), gestora: txt('gestora'), admin_fii: txt('admin_fii'),
    vac_fisica: num('vac_fisica'), vac_financeira: num('vac_financeira'),
    inadim_fii: num('inadim_fii'),
    n_imoveis: num('n_imoveis'), n_inquilinos: num('n_inquilinos'),
    maior_inquilino: num('maior_inquilino'),
    perc_atipico: num('perc_atipico'), prazo_contr: num('prazo_contr'),
    cap_rate: num('cap_rate'),
    perc_cri: num('perc_cri'), ltv: num('ltv'),
    indexador: txt('indexador'),
    taxa_adm: num('taxa_adm'), taxa_gestao: num('taxa_gestao'),
    taxa_perf: txt('taxa_perf'),

    tese: txt('tese'), riscos_obs: txt('riscos_obs'),
    observacoes: txt('observacoes'), fonte: txt('fonte'),
  };
}

// ============== RENDERIZAÇÃO ==============
function pilarLabel(k, isFII) {
  const mapa = isFII
    ? {valor:'Valuation', renda:'Renda/DY', portfolio:'Qualidade Portfólio', gestao:'Gestão/Taxas',
       diversif:'Diversificação', tim:'Timing', cons:'Consistência'}
    : {valor:'Valuation', rent:'Rentabilidade', solidez:'Solidez Financeira', cres:'Crescimento',
       div:'Dividendos', gov:'Governança', tim:'Timing'};
  return mapa[k] || k;
}

function catClass(cat) {
  const m = {
    'Valor':'cat-valor','Rent.':'cat-rent','Solidez':'cat-solidez',
    'Div.':'cat-div','Cresc.':'cat-cres','Renda':'cat-div',
    'Portfólio':'cat-fii','Gestão':'cat-gov','Diversif.':'cat-rent',
    'Gov.':'cat-gov','Timing':'cat-tim','Cons.':'cat-quali',
    'FII':'cat-fii'
  };
  return m[cat] || 'cat-quali';
}

function renderRelatorio(d) {
  // Scoring
  const res = d.isFII ? scoreFII(d) : scoreAcao(d);
  let totalScore = 0;
  Object.keys(res.pilares).forEach(k => { totalScore += res.pilares[k]; });
  totalScore = Math.max(0, Math.min(100, Math.round(totalScore)));

  // Preços / alvos
  const pGraham = grahamPrice(d.lpa, d.vpa);
  const divMediaAnual = d.histObj ? d.histObj.media : (d.dy && d.price ? (d.dy/100 * d.price) : null);
  const pBazin = bazinPrice(divMediaAnual, 0.06);
  const pBazin8 = bazinPrice(divMediaAnual, 0.08);
  const gGordon = d.histObj?.crescimento != null
    ? d.histObj.crescimento / 100
    : (d.cagr_div != null ? d.cagr_div / 100 : null);
  const pGordon = gordonPrice(divMediaAnual, gGordon);
  const zonas = calcularZonasPreco(d.price, pGraham, pBazin, d.vpa, d.isFII, d.lo52, pGordon);

  const risco = calcularRisco(d, d.isFII);
  const veridct = veredicto(totalScore, d.isFII);
  const conf = nivelConfianca(d, d.isFII);
  const pontos = gerarPontos(d, res, zonas || {}, d.isFII);

  // Margens de segurança
  const ms = (justo) => (justo && d.price) ? ((justo / d.price - 1) * 100) : null;
  const msGraham = ms(pGraham);
  const msBazin = ms(pBazin);

  // Score class
  let sCls = 's-bad';
  if (totalScore >= 75) sCls = 's-excellent';
  else if (totalScore >= 60) sCls = 's-good';
  else if (totalScore >= 45) sCls = 's-ok';

  // Phi (distância do topo)
  const phi = (d.hi52 && d.price) ? ((d.price - d.hi52) / d.hi52 * 100) : null;
  const amp = (d.hi52 && d.lo52) ? ((d.hi52 - d.lo52) / d.lo52 * 100) : null;

  // HTML
  let html = `
  <div class="rep-head">
    <div class="title-block">
      <h2>${escHTML(d.empresa)} <span class="ticker">${escHTML(d.ticker || '—')}</span></h2>
      <div class="meta">
        ${d.isFII ? '🏢 Fundo Imobiliário' : '🏭 Ação'}
        ${d.setor ? ' · ' + escHTML(d.setor) : ''}
        ${d.subsetor ? ' / ' + escHTML(d.subsetor) : ''}
        ${d.tipo_fii ? ' · ' + escHTML(d.tipo_fii.toUpperCase()) : ''}
        ${d.data_base ? ' · Data-base: ' + escHTML(d.data_base) : ''}
      </div>
    </div>
    <div class="verdict-box ${veridct.cls}">
      <div class="label">Veredicto</div>
      <div class="value">${veridct.label}</div>
    </div>
  </div>`;

  // KPIs principais
  html += `<div class="kpi-grid">
    <div class="kpi ${d.isFII?'fii':''}">
      <div class="k">Preço Atual</div>
      <div class="v">${brl(d.price)}</div>
      ${phi != null ? `<div class="s ${phi>=0?'up':'down'}">${phi.toFixed(1)}% vs máx 52s</div>` : ''}
    </div>
    <div class="kpi ${d.isFII?'fii':''}">
      <div class="k">P/VP</div>
      <div class="v">${d.pvp != null ? d.pvp.toFixed(2)+'x' : '—'}</div>
      ${d.vpa ? `<div class="s">VPA ${brl(d.vpa)}</div>` : ''}
    </div>`;

  if (!d.isFII) {
    html += `<div class="kpi">
      <div class="k">P/L</div>
      <div class="v">${d.pl != null ? (d.pl>0?d.pl.toFixed(1)+'x':'prejuízo') : '—'}</div>
      ${d.lpa ? `<div class="s">LPA ${brl(d.lpa)}</div>` : ''}
    </div>
    <div class="kpi">
      <div class="k">ROE</div>
      <div class="v">${pct(d.roe)}</div>
      ${d.roic != null ? `<div class="s">ROIC ${pct(d.roic)}</div>` : ''}
    </div>`;
  } else {
    html += `<div class="kpi fii">
      <div class="k">Cap Rate</div>
      <div class="v">${pct(d.cap_rate)}</div>
    </div>
    <div class="kpi fii">
      <div class="k">Vacância</div>
      <div class="v">${pct(d.vac_fisica)}</div>
      ${d.inadim_fii != null ? `<div class="s">Inad. ${pct(d.inadim_fii)}</div>` : ''}
    </div>`;
  }

  html += `<div class="kpi ${d.isFII?'fii':''}">
      <div class="k">Dividend Yield</div>
      <div class="v">${pct(d.dy)}</div>
      ${d.dy_5a != null ? `<div class="s">5a: ${pct(d.dy_5a)}</div>` : ''}
    </div>
    <div class="kpi ${d.isFII?'fii':''}">
      <div class="k">Risco</div>
      <div class="v" style="color:var(--${risco.cls})">${risco.nivel}</div>
      <div class="s">${risco.fatores.length} fator(es)</div>
    </div>
    <div class="kpi ${d.isFII?'fii':''}">
      <div class="k">Confiança</div>
      <div class="v" style="color:var(--${conf.cls})">${conf.nivel}</div>
      <div class="s">${conf.perc}% dos campos</div>
    </div>
  </div>`;

  // Score + Pilares
  html += `<div class="score-wrap">
    <div class="score-circle ${sCls}">
      <div class="big">${totalScore}</div>
      <div class="small">/ 100</div>
    </div>
    <div>
      <div style="font-weight:700; margin-bottom:4px;">${veridct.label}</div>
      <div style="color:var(--muted); font-size:12px; margin-bottom:10px;">${veridct.desc}</div>
      <div class="pilares">`;
  Object.keys(res.pilares).forEach(k => {
    const v = res.pilares[k];
    const maxP = res.max[k] || 1;
    const pctBar = Math.max(0, Math.min(100, (v/maxP)*100));
    html += `<div class="pilar-row">
      <div class="n">${pilarLabel(k, d.isFII)}</div>
      <div class="bar"><span style="width:${pctBar}%"></span></div>
      <div class="pts">${v}/${maxP}</div>
    </div>`;
  });
  html += `</div></div></div>`;

  // Valuation e Zonas
  html += `<div class="block"><h3>Valuation — Preços Alvo e Margens de Segurança</h3>`;
  html += `<div class="kpi-grid" style="margin-bottom:12px;">`;
  if (!d.isFII) {
    html += `<div class="kpi">
      <div class="k">Preço Graham</div>
      <div class="v">${brl(pGraham)}</div>
      ${msGraham != null ? `<div class="s ${msGraham>0?'up':'down'}">MS: ${msGraham>0?'+':''}${msGraham.toFixed(1)}%</div>` : ''}
    </div>`;
  }
  html += `<div class="kpi">
    <div class="k">Preço Bazin (6%)</div>
    <div class="v">${brl(pBazin)}</div>
    ${msBazin != null ? `<div class="s ${msBazin>0?'up':'down'}">MS: ${msBazin>0?'+':''}${msBazin.toFixed(1)}%</div>` : ''}
  </div>
  <div class="kpi">
    <div class="k">Preço Bazin (8%)</div>
    <div class="v">${brl(pBazin8)}</div>
    ${(() => { const ms8 = (pBazin8 && d.price) ? ((pBazin8/d.price - 1)*100) : null; return ms8 != null ? `<div class="s ${ms8>0?'up':'down'}">MS: ${ms8>0?'+':''}${ms8.toFixed(1)}%</div>` : '<div class="s">yield exigido maior</div>'; })()}
  </div>
  ${pGordon ? `<div class="kpi">
    <div class="k">Preço Gordon (DDM)</div>
    <div class="v">${brl(pGordon)}</div>
    ${(() => { const msG = ms(pGordon); return msG != null ? `<div class="s ${msG>0?'up':'down'}">MS: ${msG>0?'+':''}${msG.toFixed(1)}%</div>` : '<div class="s">D÷(r−g)</div>'; })()}
  </div>` : ''}`;
  if (d.isFII && d.vpa) {
    const msVPA = ms(d.vpa);
    html += `<div class="kpi fii">
      <div class="k">VPA / Cota</div>
      <div class="v">${brl(d.vpa)}</div>
      ${msVPA != null ? `<div class="s ${msVPA>0?'up':'down'}">MS: ${msVPA>0?'+':''}${msVPA.toFixed(1)}%</div>` : ''}
    </div>`;
  }
  html += `</div>`;

  if (zonas) {
    html += `<div class="price-zones">
      <div class="zone bg-good">
        <div class="z-label">Compra Ideal</div>
        <div class="z-value">${brl(zonas.ideal)}</div>
        <div class="z-desc">-25% do justo</div>
      </div>
      <div class="zone bg-ok">
        <div class="z-label">Compra Razoável</div>
        <div class="z-value">${brl(zonas.razoavel)}</div>
        <div class="z-desc">-10% do justo</div>
      </div>
      <div class="zone bg-warn">
        <div class="z-label">Valor Justo</div>
        <div class="z-value">${brl(zonas.justo)}</div>
        <div class="z-desc">preço de equilíbrio</div>
      </div>
      <div class="zone bg-bad">
        <div class="z-label">Zona de Venda</div>
        <div class="z-value">${brl(zonas.caro)}</div>
        <div class="z-desc">+20% do justo</div>
      </div>
    </div>
    <div style="margin-top:10px; padding:10px 12px; background:var(--panel2); border-radius:6px; font-size:13px; color:#cbd5e1;">
      <strong>Situação atual:</strong> ${zonas.status} — ${zonas.status_desc}
    </div>`;
  }
  html += `</div>`;

  // Pontos fortes e alertas
  html += `<div class="block"><h3>Pontos Fortes e Alertas</h3>
    <div class="twocol">
      <div>
        <div style="font-size:12px; color:var(--good); font-weight:700; margin-bottom:6px;">✅ PONTOS FORTES</div>
        <ul class="diag-list list-good">
          ${pontos.fortes.map(p => `<li><span class="mark">✓</span><span>${p}</span></li>`).join('')}
        </ul>
      </div>
      <div>
        <div style="font-size:12px; color:var(--bad); font-weight:700; margin-bottom:6px;">⚠️ ALERTAS</div>
        <ul class="diag-list list-bad">
          ${pontos.alertas.map(p => `<li><span class="mark">!</span><span>${p}</span></li>`).join('')}
        </ul>
      </div>
    </div>`;

  if (pontos.atencao.length) {
    html += `<div style="margin-top:10px;">
      <div style="font-size:12px; color:var(--warn); font-weight:700; margin-bottom:6px;">🔍 PONTOS DE ATENÇÃO</div>
      <ul class="diag-list list-neutral">
        ${pontos.atencao.map(p => `<li><span class="mark">•</span><span>${p}</span></li>`).join('')}
      </ul>
    </div>`;
  }
  html += `</div>`;

  // Risco
  if (risco.fatores.length) {
    html += `<div class="block"><h3>Fatores de Risco Quantitativos</h3>
      <ul class="diag-list list-neutral">
        ${risco.fatores.map(f => `<li><span class="mark">▸</span><span>${escHTML(f)}</span></li>`).join('')}
      </ul>
    </div>`;
  }

  // Critérios detalhados
  html += `<div class="block"><h3>Detalhamento dos Critérios (${res.crit.length} avaliados)</h3>
    <table class="crit-table">
      <thead><tr><th>Categoria</th><th>Indicador</th><th>Avaliação</th><th style="text-align:right">Pts</th></tr></thead>
      <tbody>`;
  res.crit.forEach(c => {
    const cls = c.pts > 0 ? 'pts-pos' : (c.pts < 0 ? 'pts-neg' : 'pts-neu');
    html += `<tr>
      <td><span class="cat-tag ${catClass(c.cat)}">${c.cat}</span></td>
      <td><strong>${escHTML(c.ind)}</strong></td>
      <td>${escHTML(c.desc)}</td>
      <td class="pts ${cls}">${c.pts > 0 ? '+' : ''}${c.pts}</td>
    </tr>`;
  });
  html += `</tbody></table></div>`;

  // Histórico
  if (d.hist.length) {
    html += `<div class="block"><h3>Histórico de Proventos por Ano</h3>
      <table class="crit-table">
        <thead><tr><th>Ano</th><th>Total (R$)</th><th>Variação</th></tr></thead>
        <tbody>`;
    d.hist.slice().reverse().forEach((h, i, arr) => {
      const ant = i < arr.length - 1 ? arr[i+1].val : null;
      const varPct = ant ? ((h.val/ant - 1)*100) : null;
      html += `<tr>
        <td><strong>${h.ano}</strong></td>
        <td>${brl(h.val)}</td>
        <td class="${varPct == null ? 'pts-neu' : (varPct >= 0 ? 'pts-pos' : 'pts-neg')}">
          ${varPct == null ? '—' : (varPct>=0?'+':'') + varPct.toFixed(1) + '%'}
        </td>
      </tr>`;
    });
    html += `</tbody></table>`;
    if (d.histObj) {
      html += `<div style="margin-top:10px; font-size:12px; color:var(--muted);">
        Média anual: <strong style="color:var(--text)">${brl(d.histObj.media)}</strong> ·
        Regularidade: <strong style="color:var(--text)">${Math.round(d.histObj.regularidade*100)}%</strong> ·
        Crescimento a.a.: <strong style="color:var(--text)">${d.histObj.crescimento == null ? '—' : d.histObj.crescimento.toFixed(1)+'%'}</strong> ·
        Volatilidade (CV): <strong style="color:var(--text)">${(d.histObj.cv*100).toFixed(0)}%</strong>
      </div>`;
    }
    html += `</div>`;
  }

  // Qualitativo
  if (d.tese || d.riscos_obs || d.observacoes) {
    html += `<div class="block"><h3>Análise Qualitativa</h3><div class="twocol">`;
    if (d.tese) html += `<div><div style="font-size:12px; color:var(--accent2); font-weight:700; margin-bottom:6px;">TESE DE INVESTIMENTO</div><div class="tese-box">${escHTML(d.tese)}</div></div>`;
    if (d.riscos_obs) html += `<div><div style="font-size:12px; color:var(--bad); font-weight:700; margin-bottom:6px;">RISCOS IDENTIFICADOS</div><div class="tese-box">${escHTML(d.riscos_obs)}</div></div>`;
    if (d.observacoes) html += `<div><div style="font-size:12px; color:var(--muted); font-weight:700; margin-bottom:6px;">OBSERVAÇÕES / CONTEXTO</div><div class="tese-box">${escHTML(d.observacoes)}</div></div>`;
    html += `</div></div>`;
  }

  // Plano de ação (checklist)
  html += `<div class="block"><h3>Checklist do Analista — Próximos Passos</h3>
    <ul class="diag-list list-neutral">`;
  const checklist = [];
  if (d.isFII) {
    checklist.push('Leia os últimos 3 Relatórios Gerenciais do fundo.');
    checklist.push('Confira a carteira de imóveis/CRIs e localização de cada ativo.');
    checklist.push('Verifique se há emissões recentes e efeitos de diluição.');
    if (d.maior_inquilino != null && d.maior_inquilino > 30) checklist.push(`Investigue a saúde financeira do maior inquilino (${d.maior_inquilino}% da receita).`);
    if (d.vac_fisica != null && d.vac_fisica > 10) checklist.push('Verifique se a gestora tem plano concreto para reduzir vacância.');
  } else {
    checklist.push('Leia o último Release de Resultados e DFP/ITR completos.');
    checklist.push('Analise o Formulário de Referência (seção Fatores de Risco).');
    checklist.push('Compare múltiplos com pelo menos 2 peers do mesmo setor.');
    if (d.div_ebitda != null && d.div_ebitda > 2) checklist.push('Verifique cronograma de amortização da dívida e custo médio.');
    if (d.payout != null && d.payout > 80) checklist.push('Avalie se payout é sustentável dado o capex e necessidades da empresa.');
  }
  checklist.push('Confira o histórico de entregas vs guidance (credibilidade do management).');
  checklist.push('Avalie o tamanho dessa posição na sua carteira (diversificação).');
  checklist.push('Defina preço-alvo de compra, stop e prazo de revisão da tese.');
  html += checklist.map(c => `<li><span class="mark">☐</span><span>${c}</span></li>`).join('');
  html += `</ul></div>`;

  // Fonte / footer
  html += `<div class="foot">
    <strong>Importante:</strong> esta análise é quantitativa e baseada nos dados manualmente fornecidos.
    Ela não substitui a leitura de relatórios oficiais (RI da empresa, Relatório Gerencial do FII, formulários CVM)
    nem constitui recomendação de investimento. Verifique sempre a data dos dados e considere o cenário macro.
    ${d.fonte ? '<br><strong>Fonte declarada:</strong> ' + escHTML(d.fonte) : ''}
  </div>`;

  html += `<div class="actions" style="margin-top:16px;">
    <button class="btn sec" onclick="window.print()">🖨 Imprimir / PDF</button>
    <button class="btn sec" onclick="exportarJSON()">💾 Exportar JSON</button>
  </div>`;

  return html;
}

let ultimoRelatorio = null;
function exportarJSON() {
  if (!ultimoRelatorio) return alert('Gere uma análise primeiro.');
  const blob = new Blob([JSON.stringify(ultimoRelatorio, null, 2)], {type:'application/json'});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = (ultimoRelatorio.ticker || 'analise') + '_' + new Date().toISOString().slice(0,10) + '.json';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function analisar() {
  const d = coletar();
  if (!d.price || d.price <= 0) {
    alert('Preencha ao menos o Preço Atual (aba Mercado).');
    return;
  }
  ultimoRelatorio = d;
  $('resultado').innerHTML = renderRelatorio(d);
  $('resultado').scrollIntoView({behavior:'smooth', block:'start'});
}

// Inicialização
atualizarTipo();
// Data base hoje
(function() {
  const hoje = new Date();
  const ano = hoje.getFullYear();
  const mes = String(hoje.getMonth() + 1).padStart(2, '0');
  const dia = String(hoje.getDate()).padStart(2, '0');
  if ($('data_base')) $('data_base').value = `${ano}-${mes}-${dia}`;
})();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # silencia log

    def do_GET(self):
        path = self.path.split("?")[0]
        if path not in ("/", "/index.html"):
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def do_POST(self):
        self.send_response(405)
        self.send_header("Allow", "GET")
        self.end_headers()


class ReusableServer(HTTPServer):
    allow_reuse_address = True


def iniciar(porta_inicial=PORTA, tentativas=10):
    for p in range(porta_inicial, porta_inicial + tentativas):
        try:
            return ReusableServer(("127.0.0.1", p), Handler), p
        except OSError:
            continue
    raise OSError(f"Nenhuma porta livre entre {porta_inicial} e {porta_inicial + tentativas - 1}")


if __name__ == "__main__":
    try:
        servidor, porta = iniciar()
    except OSError as e:
        print(f"ERRO: {e}")
        raise SystemExit(1)

    print("=" * 64)
    print("  Radar B3 · Análise Fundamentalista Profunda (Manual)")
    print(f"  Servidor local: http://localhost:{porta}")
    print("  Pressione Ctrl+C para encerrar.")
    print("=" * 64)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        servidor.server_close()
