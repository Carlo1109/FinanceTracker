"""
Strato grafico "2026": si applica sopra al tema di base (style.py) e a quello
per telefono (mobile.py) senza toccarli.

Linee guida:
- superfici più pulite (niente sfumature radiali su ogni card), bordi sottili
  e ombre morbide, uguali in chiaro e in scuro grazie alle variabili --ft-*;
- importi in Manrope con cifre a larghezza fissa (si leggono in colonna),
  Fraunces solo per titoli e marchio;
- colori con un significato: entrate verdi, uscite rosa/rosse,
  investimenti viola, accento scelto dall'utente per il resto.

Usa solo variabili CSS: è un testo fisso, sul telefono viene caricato una
volta sola dalla pagina di avvio (ft.css).
"""

REFRESH_CSS = r"""
/* Titolo della pagina con l'occhio della privacy accanto. */
.st-key-ft_title_row {
    gap: 10px !important;
    flex-wrap: nowrap !important;
}

.st-key-ft_privacy_toggle button {
    width: 34px;
    height: 34px;
    min-height: 34px !important;
    padding: 0 !important;
    border-radius: 10px !important;
    border: none !important;
    background: var(--ft-raised) !important;
    color: var(--ft-muted) !important;
}

.st-key-ft_privacy_toggle [data-testid="stIconMaterial"] {
    font-size: 18px !important;
    color: var(--ft-muted) !important;
}

.st-key-ft_privacy_toggle button:hover [data-testid="stIconMaterial"] {
    color: var(--ft-text) !important;
}

/* Liquidità che «conta»: nascosta finché non parte il conteggio. Per
   sicurezza compare comunque dopo 1,2 s (se lo script non partisse).
   visibility e non opacity: le dissolvenze degli elementi nuovi animano
   l'opacità e la riaccendevano subito; !important perché sul telefono
   le animazioni delle card sono spente (mobile.py). */
.ft-hero-value.is-counting {
    visibility: hidden;
    animation: ft-count-reveal 0s linear 1.2s forwards !important;
}

@keyframes ft-count-reveal {
    to { visibility: visible; }
}

/* Spazio della barra di scorrimento sempre riservato: cambiando pagina
   (pagina nuova ancora corta, senza barra) la larghezza non cambia, quindi
   il contenuto non salta di lato e la barra in basso non si allunga. */
[data-testid="stMain"] {
    scrollbar-gutter: stable;
}

/* Pulsante «Torna su» e numeri che contano: componenti senza nulla da disegnare. */
.st-key-ft_count_up,
.st-key-ft_back_to_top {
    display: none !important;
}

.ft-to-top {
    position: fixed;
    right: calc(22px + var(--ft-scrollbar-w, 0px));
    bottom: 24px;
    z-index: 999990;
    width: 44px;
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    border: 1px solid var(--ft-border-strong);
    background: var(--ft-panel-solid);
    color: var(--ft-text);
    box-shadow: var(--ft-shadow-soft);
    cursor: pointer;
    opacity: 0;
    transform: translateY(10px) scale(0.9);
    pointer-events: none;
    transition: opacity 180ms ease, transform 180ms ease, background 160ms ease;
}

.ft-to-top.is-on {
    opacity: 1;
    transform: none;
    pointer-events: auto;
}

.ft-to-top:hover {
    background: rgba(var(--ft-accent-rgb), 0.16);
    color: var(--ft-accent-strong);
}

/* Vetro smerigliato come la barra in basso (sul telefono è un'eccezione
   alle sfocature spente, mobile.py: è piccolo e costa poco). */
@supports ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    .ft-to-top {
        background: color-mix(in srgb, var(--ft-panel-solid) 68%, transparent);
        -webkit-backdrop-filter: blur(16px) saturate(160%) !important;
        backdrop-filter: blur(16px) saturate(160%) !important;
    }
}

/* Card della Home che si toccano (aprono Movimenti). */
.ft-kpi.is-clickable {
    cursor: pointer;
}

/* Riscontro al tocco su card, righe, voci del menu e barra in basso
   (classe messa per un attimo da page_transition.py). */
.ft-kpi.is-clickable,
[data-testid="stPageLink"] a {
    transition: transform 120ms ease, background 120ms ease;
}

.ft-kpi.is-clickable.ft-pressed,
.ft-kpi.is-clickable.is-pressed {
    transform: scale(0.97);
    /* Velo nel colore della card (verde, rosso, viola), sopra il suo fondo. */
    background:
        linear-gradient(rgba(var(--tone-rgb), 0.12), rgba(var(--tone-rgb), 0.12)),
        var(--ft-panel);
}

[data-testid="stPageLink"] a.ft-pressed {
    transform: scale(0.95) !important;
    background: rgba(var(--ft-accent-rgb), 0.14) !important;
}

.ft-cat-row.is-clickable:active,
.ft-special-row.is-clickable:active,
.ft-cat-row.is-clickable.ft-pressed,
.ft-special-row.is-clickable.ft-pressed {
    background: rgba(var(--ft-accent-rgb), 0.10);
}

/* Freccia «›» in alto a destra, come le righe che si toccano. */
.ft-kpi.is-clickable .ft-kpi-head::after {
    content: "›";
    margin-left: auto;
    color: var(--ft-muted);
    font-size: 22px;
    font-weight: 500;
    line-height: 1;
}

/* Modalità privacy: --ft-private vale blur(…) solo con gli importi nascosti. */
.ft-hero-value, .ft-hero-stat strong, .ft-kpi-value, .ft-split-legend span,
.ft-info-card-amount, .ft-info-card:not(:has(.ft-info-card-amount)) .ft-info-card-value,
.ft-cat-amount, .ft-cat-total strong, .ft-special-amount, .ft-special-quota b,
.ft-highlight-copy b, .ft-cmp-table td:not(:first-child), .ft-top-amount,
.ft-spec-month-total, .ft-spec-year-total span:last-child {
    filter: var(--ft-private, none);
    transition: filter 180ms ease;
}

/* ================================================================ base */

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(1200px 520px at 12% -12%, rgba(var(--ft-accent-rgb), var(--ft-glow-alpha)), transparent 60%),
        radial-gradient(900px 480px at 100% 0%, rgba(var(--ft-investment-rgb), calc(var(--ft-glow-alpha) * 0.4)), transparent 60%),
        linear-gradient(180deg, var(--ft-bg-0) 0%, var(--ft-bg-1) 60%, var(--ft-bg-2) 100%) !important;
    background-attachment: fixed !important;
}

.block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1480px;
}

h1 {
    font-size: clamp(30px, 2.6vw, 40px) !important;
    letter-spacing: -0.035em !important;
    line-height: 1.05 !important;
    margin-bottom: 0.1rem !important;
}

[data-testid="stCaption"],
[data-testid="stCaptionContainer"] {
    color: var(--ft-muted) !important;
}

.ft-kicker {
    font-family: var(--ft-font);
    font-size: 11.5px;
    line-height: 1.2;
    font-weight: 750;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ft-muted);
}

.ft-section-title {
    font-size: 1.28rem !important;
    margin: 1.6rem 0 0.7rem 0 !important;
    display: flex;
    align-items: center;
    gap: 10px;
}

.ft-section-title::after {
    content: "";
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, var(--ft-border-strong), transparent);
    margin-left: 6px;
}

.ft-section-sub {
    margin: -0.45rem 0 0.8rem 0;
    font-size: 13px;
    color: var(--ft-muted);
}

/* Superfici: card, pannelli e contenitori con bordo hanno tutti lo stesso aspetto. */
.ft-dashboard-card,
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ft-distribution-anchor),
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ft-chart-card-anchor),
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ft-panel-anchor),
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ft-settings-anchor),
div[class*="st-key-ft_dashboard_chart_card"],
div[class*="st-key-ft_dashboard_distribution_card"],
div[class*="st-key-ft_dashboard_expense_distribution"],
div[class*="st-key-ft_dashboard_income_distribution"],
div[class*="st-key-ft_report_card"] {
    background: var(--ft-panel) !important;
    border: 1px solid var(--ft-border) !important;
    border-radius: var(--ft-radius) !important;
    box-shadow: var(--ft-shadow) !important;
}

div[class*="st-key-ft_report_card"] {
    padding: 18px 18px 14px 18px !important;
}

/* ================================================================ chip delta */

.ft-delta {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    width: fit-content;
    max-width: 100%;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 750;
    line-height: 1.35;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    color: var(--ft-muted);
    background: var(--ft-raised);
    box-shadow: inset 0 0 0 1px var(--ft-border);
}

.ft-delta.is-good {
    color: var(--ft-income);
    background: rgba(var(--ft-income-rgb), 0.12);
    box-shadow: inset 0 0 0 1px rgba(var(--ft-income-rgb), 0.22);
}

.ft-delta.is-bad {
    color: var(--ft-danger);
    background: rgba(var(--ft-danger-rgb), 0.12);
    box-shadow: inset 0 0 0 1px rgba(var(--ft-danger-rgb), 0.22);
}

.ft-delta.is-info {
    color: var(--ft-accent-strong);
    background: rgba(var(--ft-accent-rgb), 0.12);
    box-shadow: inset 0 0 0 1px rgba(var(--ft-accent-rgb), 0.22);
}

/* ================================================================ hero */

.ft-hero {
    position: relative;
    display: grid;
    grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
    align-items: stretch;
    gap: 28px;
    margin: 6px 0 14px 0;
    padding: 30px 32px;
    border-radius: 26px;
    overflow: hidden;
    background:
        radial-gradient(600px 260px at 0% 0%, rgba(var(--ft-accent-rgb), 0.20), transparent 70%),
        var(--ft-panel);
    border: 1px solid var(--ft-border);
    box-shadow: var(--ft-shadow);
    animation: ft-fade-up 260ms ease-out;
}

.ft-hero::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: inherit;
    pointer-events: none;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.05), transparent 40%);
}

.ft-hero-main {
    display: flex;
    flex-direction: column;
    justify-content: center;
    min-width: 0;
}

.ft-hero-value {
    margin-top: 10px;
    font-family: var(--ft-font) !important;
    font-weight: 800 !important;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.045em;
    line-height: 1 !important;
    font-size: clamp(38px, 4.6vw, 64px) !important;
}

.ft-hero-value.is-long,
.ft-hero-value.is-huge {
    font-size: clamp(32px, 3.8vw, 52px) !important;
}

.ft-hero-row {
    margin-top: 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 12px;
}

.ft-hero-context {
    font-size: 13px;
    font-weight: 650;
    color: var(--ft-muted);
}

.ft-hero-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 22px;
    margin-top: 18px;
}

.ft-hero-stat span {
    display: block;
    font-size: 12px;
    font-weight: 650;
    color: var(--ft-muted);
}

.ft-hero-stat strong {
    font-size: 17px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}

.ft-hero-spark {
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    min-width: 0;
}

.ft-hero-spark-caption {
    align-self: flex-end;
    margin-bottom: 8px;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.04em;
    color: var(--ft-subtle);
}

.ft-spark {
    width: 100%;
    height: 110px;
    overflow: visible;
}

.ft-spark-box {
    position: relative;
}

/* Fuori dall'SVG: lì dentro, stirato, il punto diventava un ovale. */
.ft-spark-dot {
    position: absolute;
    width: 9px;
    height: 9px;
    margin: -4.5px 0 0 -4.5px;
    border-radius: 999px;
}

/* All'arrivo sulla Home la linea si disegna mentre la Liquidità conta, poi il
   punto pulsa una volta. !important: sul telefono le animazioni sono spente. */
.ft-hero-spark.is-drawing .ft-spark {
    animation: ft-spark-draw 900ms cubic-bezier(0.4, 0, 0.2, 1) backwards !important;
}

.ft-hero-spark.is-drawing .ft-spark-dot {
    animation: ft-spark-pulse 700ms 820ms ease-out backwards !important;
}

@keyframes ft-spark-draw {
    from { clip-path: inset(-12px 100% -12px -12px); }
    to { clip-path: inset(-12px -12px -12px -12px); }
}

@keyframes ft-spark-pulse {
    0% { transform: scale(0); box-shadow: 0 0 0 0 currentColor; }
    45% { transform: scale(1.35); }
    100% { transform: scale(1); box-shadow: 0 0 0 16px transparent; }
}

@media (prefers-reduced-motion: reduce) {
    .ft-hero-spark.is-drawing .ft-spark,
    .ft-hero-spark.is-drawing .ft-spark-dot,
    .ft-undo-check path {
        animation: none !important;
    }
}

.ft-spark-zero {
    stroke: var(--ft-border-strong);
    stroke-width: 1;
    stroke-dasharray: 3 5;
    vector-effect: non-scaling-stroke;
}

/* ================================================================ KPI */

.ft-kpi {
    position: relative;
    min-height: 136px;
    height: 100%;
    padding: 18px 18px 16px 18px;
    border-radius: var(--ft-radius);
    background: var(--ft-panel);
    border: 1px solid var(--ft-border);
    box-shadow: var(--ft-shadow);
    display: flex;
    flex-direction: column;
    gap: 10px;
    box-sizing: border-box;
    container-type: inline-size;
    overflow: hidden;
    transition: transform 160ms ease, border-color 160ms ease;
    animation: ft-fade-up 280ms ease-out;
}

.ft-kpi:hover {
    transform: translateY(-2px);
    border-color: var(--ft-border-strong);
}

.ft-kpi::before {
    content: "";
    position: absolute;
    inset: 0 0 auto 0;
    height: 2px;
    background: linear-gradient(90deg, rgba(var(--tone-rgb), 0.9), rgba(var(--tone-rgb), 0));
}

.ft-kpi.is-income { --tone-rgb: var(--ft-income-rgb); }
.ft-kpi.is-expense { --tone-rgb: var(--ft-danger-rgb); }
.ft-kpi.is-investment { --tone-rgb: var(--ft-investment-rgb); }
.ft-kpi.is-accent { --tone-rgb: var(--ft-accent-rgb); }

.ft-kpi-head {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
}

.ft-kpi-icon {
    flex: 0 0 30px;
    width: 30px;
    height: 30px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    font-weight: 900;
    color: rgb(var(--tone-rgb));
    background: rgba(var(--tone-rgb), 0.14);
    box-shadow: inset 0 0 0 1px rgba(var(--tone-rgb), 0.22);
}

.ft-kpi-value {
    margin-top: 0 !important;
    font-family: var(--ft-font) !important;
    font-weight: 800 !important;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.035em;
    line-height: 1.05 !important;
    font-size: clamp(18px, 12cqi, 32px) !important;
}

/* Il valore non si schiaccia mai, anche con righe in più nella card. */
.ft-kpi-value { flex-shrink: 0; }

.ft-kpi-value.is-long { font-size: clamp(16px, 10cqi, 27px) !important; }
.ft-kpi-value.is-huge { font-size: clamp(14px, 8.6cqi, 23px) !important; }

/* Streamlit toglie 16px sotto ai testi: la card «Bilancio» (che non si tocca)
   veniva più alta delle altre. */
[data-testid="stMarkdownContainer"]:has(> .ft-kpi-card) {
    margin-bottom: 0 !important;
}

/* Spazio tra la riga dei KPI e quella delle card informative. */
[data-testid="stHorizontalBlock"]:has(.ft-kpi-card) {
    margin-bottom: 4px;
}

.ft-kpi-foot {
    margin-top: auto;
    min-height: 22px;
}

.ft-kpi-foot:empty {
    display: none;
}

.ft-kpi:not(:has(.ft-delta)) {
    min-height: 104px;
}

/* ================================================================ info card */

/* Altezza fissa: le quattro card restano uguali con o senza confronto
   («↑ … vs prec.»), che c'è solo per alcuni periodi. */
.ft-info-card {
    height: 156px !important;
    min-height: 156px !important;
    max-height: 156px !important;
    padding: 18px !important;
    border-radius: var(--ft-radius) !important;
    background: var(--ft-panel) !important;
    border: 1px solid var(--ft-border) !important;
    box-shadow: var(--ft-shadow) !important;
    color: var(--ft-info-value, var(--ft-text)) !important;
    gap: 0;
}

.ft-info-card-value {
    margin-top: 12px !important;
    font-family: var(--ft-font) !important;
    font-size: clamp(17px, 1.35vw, 21px) !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
    color: var(--ft-info-value, var(--ft-text)) !important;
    min-height: 0 !important;
}

.ft-info-card-amount {
    /* Subito sotto il nome (prima in fondo alla card, con un vuoto in mezzo). */
    margin-top: 4px !important;
    font-family: var(--ft-font) !important;
    font-weight: 800 !important;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.03em;
    font-size: clamp(20px, 1.7vw, 27px) !important;
    color: var(--ft-accent-strong) !important;
}

/* Spesa principale in rosso, fonte principale in verde (come uscite ed entrate). */
.ft-info-card.is-expense .ft-info-card-amount {
    color: var(--ft-danger) !important;
}

.ft-info-card.is-income .ft-info-card-amount {
    color: var(--ft-income) !important;
}

.ft-info-card-share {
    --c: var(--ft-danger);
    width: 100%;
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 12px;
    font-size: 12px;
    line-height: 1.35;
    font-weight: 600;
    white-space: nowrap;
}

.ft-info-card.is-income .ft-info-card-share {
    --c: var(--ft-income);
}

.ft-info-card-share span {
    color: var(--ft-muted);
}

.ft-info-card-sub {
    margin-top: 10px;
}

.ft-info-card-footer {
    margin-top: 8px;
    font-size: 12px;
    line-height: 1.35;
    font-weight: 600;
    color: var(--ft-muted);
    /* Una riga: la card non si allunga (testo intero al passaggio del mouse). */
    max-width: 100%;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* ================================================================ categorie */

.ft-card-label {
    margin-bottom: 6px;
}

.ft-category-scroll {
    overflow-y: auto;
    overflow-x: hidden;
    padding-right: 6px;
    margin-right: -2px;
    overscroll-behavior: contain;
}

.ft-cat-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 9px 4px;
    border-radius: 12px;
}

.ft-cat-row + .ft-cat-row {
    border-top: 1px solid var(--ft-border);
}

/* Azioni dei filtri: «Azzera» discreto; «Applica filtri» quieto finché non
   ci sono modifiche, acceso quando ce ne sono (stato in .ft-filters-state). */
[class*="_filters__actions"] [data-testid="stElementContainer"]:has(.ft-filters-state) {
    display: none !important;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button {
    height: 40px !important;
    min-height: 40px !important;
    padding: 0 12px !important;
    border: none !important;
    border-radius: 12px !important;
    background: transparent !important;
    box-shadow: none !important;
    color: var(--ft-muted) !important;
    transition: color 160ms ease, background 160ms ease;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button:hover {
    color: var(--ft-text) !important;
    background: var(--ft-raised) !important;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button:disabled {
    opacity: 0.4;
    cursor: default;
}

div[class*="_filters__actions"] div[class*="_filters__apply_btn"] button {
    height: 40px !important;
    min-height: 40px !important;
    min-width: 168px;
    padding: 0 18px !important;
    border-radius: 12px !important;
    background: var(--ft-raised) !important;
    border: 1px solid var(--ft-border-strong) !important;
    box-shadow: none !important;
    color: var(--ft-muted) !important;
    transition: background 180ms ease, color 180ms ease, box-shadow 180ms ease;
}

div[class*="_filters__actions"]:has(.ft-filters-state.is-pending) div[class*="_filters__apply_btn"] button {
    background: var(--ft-accent-strong) !important;
    border-color: transparent !important;
    color: var(--ft-primary-btn-text) !important;
    box-shadow: 0 10px 22px -12px rgba(var(--ft-accent-rgb), 0.9) !important;
}

/* Colori del testo e dell'icona scritti per esteso: tra pulsante e testo c'è
   un elemento col colore del testo normale, quindi «inherit» non basta. */
div[class*="_filters__actions"] .stButton > button p {
    font-weight: 700 !important;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button :is(p, [data-testid="stIconMaterial"]) {
    color: var(--ft-muted) !important;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button:hover :is(p, [data-testid="stIconMaterial"]),
div[class*="_filters__actions"] div[class*="_filters__apply_btn"] button :is(p, [data-testid="stIconMaterial"]) {
    color: var(--ft-text) !important;
}

div[class*="_filters__actions"]:has(.ft-filters-state.is-pending) div[class*="_filters__apply_btn"] button :is(p, [data-testid="stIconMaterial"]) {
    color: var(--ft-primary-btn-text) !important;
}

/* Elenco categorie cliccabile (componente): stesso margine sotto di prima,
   quando era un blocco markdown. */
div[class*="st-key-catlist_"] [data-testid="stBidiComponentRegular"] {
    margin-bottom: -16px;
}

/* Righe che si toccano (Home: categoria → Movimenti, spesa speciale → modifica). */
.ft-cat-row.is-clickable,
.ft-special-row.is-clickable {
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
    transition: background 140ms ease;
}

.ft-special-row.is-clickable {
    padding-left: 8px;
    border-radius: 12px;
}

/* Solo con un mouse vero: sul telefono :hover resta attivo dopo il tocco. */
@media (hover: hover) {
    .ft-cat-row.is-clickable:hover,
    .ft-special-row.is-clickable:hover {
        background: rgba(var(--ft-accent-rgb), 0.10);
    }
}

/* ☰: col suggerimento attorno perdeva lo stile dei pulsanti (restava blu notte). */
:is(.st-key-close_navigation, .st-key-open_navigation) button {
    background: var(--ft-input-bg) !important;
    border: 1px solid var(--ft-border) !important;
}

/* Fetta della ciambella sotto al mouse: la sua riga resta accesa. */
.ft-cat-row {
    transition: opacity 140ms ease, background 140ms ease;
}

.ft-category-scroll.has-active .ft-cat-row:not(.is-on) {
    opacity: 0.4;
}

.ft-cat-row.is-on {
    background: rgba(var(--ft-accent-rgb), 0.10);
}

/* Freccia: fa capire che la riga porta da qualche parte. */
.ft-cat-row.is-clickable::after,
.ft-special-row.is-clickable::after {
    content: "›";
    color: var(--ft-muted);
    font-size: 22px;
    font-weight: 500;
    line-height: 1;
}

.ft-cat-row.is-clickable::after {
    /* Stretta: la riga resta larga quasi come prima. */
    flex: 0 0 7px;
    width: 7px;
    margin-left: -6px;
    font-size: 18px;
    text-align: right;
}

.ft-special-row.is-clickable {
    position: relative;
    padding-right: 30px;
}

.ft-special-row.is-clickable::after {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
}

.ft-cat-row.is-clickable:focus-visible,
.ft-special-row.is-clickable:focus-visible {
    outline: 2px solid rgba(var(--ft-accent-rgb), 0.6);
    outline-offset: -2px;
}

.ft-cat-icon {
    flex: 0 0 34px;
    width: 34px;
    height: 34px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    background: var(--ft-raised);
    background: color-mix(in srgb, var(--c) 16%, transparent);
    box-shadow: inset 0 0 0 1px var(--ft-border);
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--c) 28%, transparent);
}

.ft-cat-body {
    flex: 1;
    min-width: 0;
}

.ft-cat-line {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.ft-cat-line.is-sub {
    margin-top: 6px;
}

.ft-cat-name {
    font-size: 14px;
    font-weight: 700;
    color: var(--ft-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.ft-cat-amount {
    flex-shrink: 0;
    font-size: 14.5px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: var(--ft-text);
}

.ft-cat-track {
    flex: 1;
    height: 6px;
    border-radius: 99px;
    background: var(--ft-raised);
    overflow: hidden;
}

.ft-cat-track > div {
    height: 100%;
    border-radius: 99px;
    background: var(--c);
}

.ft-cat-pct {
    flex: 0 0 46px;
    text-align: right;
    font-size: 12px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    color: var(--ft-muted);
}

.ft-cat-total {
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid var(--ft-border-strong);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
}

.ft-cat-total strong {
    font-size: 19px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    color: var(--ft-text);
}

/* ================================================================ spese speciali */

.ft-special-row {
    display: flex;
    justify-content: space-between;
    gap: 18px;
    padding: 16px 2px;
    flex-wrap: wrap;
}

.ft-special-row + .ft-special-row {
    border-top: 1px solid var(--ft-border);
}

.ft-special-main {
    min-width: min(100%, 280px);
    flex: 1;
}

.ft-special-title {
    font-size: 15px;
    font-weight: 750;
    color: var(--ft-text);
}

.ft-special-meta,
.ft-special-detail {
    margin-top: 8px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    font-size: 12px;
    color: var(--ft-muted);
}

.ft-special-cat,
.ft-special-range,
.ft-special-mode {
    padding: 3px 9px;
    border-radius: 8px;
    font-size: 11.5px;
    font-weight: 750;
    background: var(--ft-raised);
    box-shadow: inset 0 0 0 1px var(--ft-border);
}

.ft-special-range {
    color: var(--ft-accent-strong);
    background: rgba(var(--ft-accent-rgb), 0.10);
    box-shadow: inset 0 0 0 1px rgba(var(--ft-accent-rgb), 0.22);
}

.ft-special-quota b {
    color: var(--ft-accent-strong);
}

.ft-special-note {
    margin-top: 10px;
    font-size: 13px;
    font-style: italic;
    color: var(--ft-muted);
}

.ft-special-amount {
    font-size: 20px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: var(--ft-danger);
    white-space: nowrap;
}

/* ================================================================ vuoto */

.ft-empty-hero {
    margin-top: 12px;
    padding: 40px 32px 34px 32px;
    border-radius: 26px;
    background:
        radial-gradient(520px 260px at 0% 0%, rgba(var(--ft-accent-rgb), 0.22), transparent 70%),
        var(--ft-panel);
    border: 1px solid var(--ft-border);
    box-shadow: var(--ft-shadow);
    animation: ft-fade-up 320ms ease-out;
}

.ft-empty-title {
    font-family: var(--ft-display);
    font-size: clamp(34px, 4vw, 50px);
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.04;
    color: var(--ft-text);
}

.ft-empty-title span {
    color: var(--ft-accent-strong);
}

.ft-empty-chip {
    margin-top: 12px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 12px;
    border-radius: 999px;
    background: rgba(var(--ft-accent-rgb), 0.14);
    color: var(--ft-accent-strong);
    font-size: 12px;
    font-weight: 750;
}

.ft-empty-chip span {
    width: 8px;
    height: 8px;
    border-radius: 99px;
    background: var(--ft-accent);
    box-shadow: 0 0 0 3px rgba(var(--ft-accent-rgb), 0.25);
}

.ft-empty-copy {
    margin-top: 14px;
    max-width: 36rem;
    font-size: 16px;
    line-height: 1.55;
    color: var(--ft-muted);
}

/* Passi tutti della stessa larghezza (in fila su PC, uno sotto l'altro sul
   telefono): bordi e testi allineati invece di pillole di misure diverse. */
.ft-empty-steps {
    margin-top: 22px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px;
}

.ft-empty-steps > div {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    border-radius: 14px;
    background: var(--ft-raised);
    box-shadow: inset 0 0 0 1px var(--ft-border);
    font-size: 13.5px;
    font-weight: 650;
    color: var(--ft-text);
}

.ft-empty-steps b {
    width: 24px;
    height: 24px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--ft-accent);
    color: var(--ft-primary-btn-text);
    font-size: 12px;
}

/* ================================================================ filtri */

.st-key-ft_filter_bar {
    padding: 14px 18px 14px 18px;
    margin-bottom: 6px;
    border-radius: var(--ft-radius);
    background: var(--ft-panel-soft);
    border: 1px solid var(--ft-border);
}

/* Nuovo movimento: Uscita / Entrata e importo grande. */
.st-key-ft_entry_type [role="radiogroup"],
.st-key-ft_entry_type [data-testid="stButtonGroup"] > div {
    width: 100%;
}

.st-key-ft_entry_type [data-testid="stButtonGroup"] button {
    flex: 1 1 0 !important;
    min-height: 46px !important;
    --tone-rgb: var(--ft-danger-rgb);
}

.st-key-ft_entry_type [data-testid="stButtonGroup"] button:last-of-type {
    --tone-rgb: var(--ft-income-rgb);
}

.st-key-ft_entry_type.st-key-ft_entry_type [data-testid="stButtonGroup"] button:is([kind*="Active"], [aria-checked="true"]) {
    background: rgba(var(--tone-rgb), 0.16) !important;
    border-color: rgba(var(--tone-rgb), 0.6) !important;
}

.st-key-ft_entry_type.st-key-ft_entry_type [data-testid="stButtonGroup"] button:is([kind*="Active"], [aria-checked="true"]) p {
    color: rgb(var(--tone-rgb)) !important;
    font-weight: 800 !important;
}

.st-key-ft_amount.st-key-ft_amount [data-testid="stTextInputRootElement"] {
    height: 68px !important;
}

.st-key-ft_amount.st-key-ft_amount input {
    font-size: 32px !important;
    font-weight: 800 !important;
    font-variant-numeric: tabular-nums;
}

[data-testid="stPills"] button,
[data-testid="stButtonGroup"] button {
    border-radius: 999px !important;
    font-weight: 650 !important;
    transition: background 120ms ease, border-color 120ms ease, color 120ms ease !important;
}

[data-testid="stPills"] button[kind*="Active"],
[data-testid="stPills"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[kind*="Active"],
[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"] {
    background: rgba(var(--ft-accent-rgb), 0.16) !important;
    border-color: rgba(var(--ft-accent-rgb), 0.55) !important;
    color: var(--ft-text) !important;
}

/* Scelta singola (Mese/Anno): pillole staccate come i conti, non un blocco
   unico. Sul telefono (Streamlit più nuovo) il selezionato è aria-checked
   e prendeva il colore di Streamlit invece del tono dell'app. */
[data-testid="stButtonGroup"] [role="radiogroup"] {
    column-gap: 4px !important;
}

[data-testid="stButtonGroup"] [role="radiogroup"] > button {
    border-left-width: 1px !important;
    border-left-style: solid !important;
    margin-left: 0 !important;
    border-radius: 999px !important;
}

[data-testid="stButtonGroup"] [role="radiogroup"] > button:not([kind*="Active"]):not([aria-checked="true"]) {
    border-color: var(--ft-border) !important;
}

/* Schede (Riepilogo/Spese speciali, Impostazioni) sul telefono: la riga sotto
   la scheda scelta è un elemento a parte nello Streamlit più nuovo. */
[data-testid="stTab"] .react-aria-SelectionIndicator {
    background: var(--ft-accent) !important;
}

[data-testid="stTab"] p {
    color: var(--ft-muted) !important;
    font-weight: 700 !important;
}

[data-testid="stTab"][aria-selected="true"] p {
    color: var(--ft-text) !important;
}

/* Expander (filtri su telefono, sezioni impostazioni). */
div[data-testid="stExpander"] details {
    border-radius: var(--ft-radius-sm) !important;
    border: 1px solid var(--ft-border) !important;
    background: var(--ft-panel-soft) !important;
}

div[data-testid="stExpander"] summary p {
    font-weight: 700 !important;
}

/* ================================================================ pulsanti */

.stButton > button,
.stDownloadButton > button,
[data-testid="stDownloadButton"] button,
[data-testid="stFormSubmitButton"] button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    transition: transform 120ms ease, background 140ms ease, border-color 140ms ease, box-shadow 140ms ease !important;
}

.stButton > button:active,
.stDownloadButton > button:active {
    transform: scale(0.98);
}

.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] {
    background: linear-gradient(180deg, var(--ft-accent), var(--ft-accent-strong)) !important;
    border: 0 !important;
    color: var(--ft-primary-btn-text) !important;
    box-shadow: 0 8px 20px -10px rgba(var(--ft-accent-rgb), 0.9) !important;
}

.stButton > button[kind="primary"] p,
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] p {
    color: var(--ft-primary-btn-text) !important;
}

/* ================================================================ navigazione desktop */

.ft-nav-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 2px 0;
    min-width: 0;
}

.ft-nav-brand > div {
    min-width: 0;
}

.ft-nav-brand img {
    flex: 0 0 38px;
    width: 38px;
    height: 38px;
    border-radius: 13px;
    box-shadow: 0 8px 18px -8px rgba(0, 0, 0, 0.5);
}

.ft-nav-brand-name {
    font-family: var(--ft-display);
    font-size: clamp(15px, 1.25vw, 19px);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.05;
    white-space: nowrap;
}

.ft-nav-brand-sub {
    margin-top: 3px;
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11.5px;
    font-weight: 650;
    color: var(--ft-muted);
}

.ft-nav-brand-sub .ft-version-chip {
    padding: 1px 7px;
    border-radius: 6px;
    font-size: 10.5px;
}

[data-testid="stColumn"]:has(.ft-navigation-anchor)
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ft-navigation-anchor) {
    background: var(--ft-panel) !important;
    border-radius: 24px !important;
}

[data-testid="stColumn"]:has(.ft-navigation-anchor) :is([data-testid="stElementContainer"]:has([data-testid="stPageLink"]), [data-testid="stPageLink"], [data-testid="stPageLink"] > div, [data-testid="stPageLink"] a) {
    width: 100% !important;
    box-sizing: border-box !important;
}

[data-testid="stColumn"]:has(.ft-navigation-anchor) [data-testid="stPageLink"] a {
    min-height: 42px !important;
    padding: 0 9px !important;
    margin: 2px 0 !important;
    border-radius: 12px !important;
}

[data-testid="stColumn"]:has(.ft-navigation-anchor) [data-testid="stPageLink"] a[aria-current="page"] {
    background: rgba(var(--ft-accent-rgb), 0.14) !important;
    border-color: transparent !important;
    box-shadow: inset 3px 0 0 var(--ft-accent);
}

[data-testid="stColumn"]:has(.ft-navigation-anchor) hr {
    margin: 12px 0 6px 0 !important;
    border-color: var(--ft-border) !important;
}

/* ================================================================ annulla */

.ft-undo-timer {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 3px;
    background: var(--ft-raised);
    overflow: hidden;
}

.ft-undo-timer > span {
    display: block;
    height: 100%;
    width: 100%;
    border-radius: 99px;
    background: var(--ft-accent);
    transform-origin: left center;
    animation-name: ft-undo-shrink;
    animation-timing-function: linear;
    animation-fill-mode: forwards;
}

@keyframes ft-undo-shrink {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
}

/* ================================================================ import */

/* Attesa di import e backup (creata da page_transition.py): copre la pagina, così
   non si tocca niente a metà. La barra è uno pseudo-elemento perché sul
   telefono gli elementi «ft-» hanno le animazioni spente (mobile.py). */
#ft-busy {
    position: fixed;
    inset: 0;
    z-index: 1000000;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--ft-dialog-overlay);
}

.ft-busy-card {
    width: min(280px, calc(100vw - 56px));
    box-sizing: border-box;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid var(--ft-border);
    background: var(--ft-menu-bg);
    color: var(--ft-text);
    font: 700 16px var(--ft-font);
    text-align: center;
}

.ft-busy-card::after {
    content: "";
    display: block;
    height: 4px;
    margin-top: 18px;
    border-radius: 4px;
    background: linear-gradient(var(--ft-accent), var(--ft-accent)) no-repeat
        rgba(var(--ft-accent-rgb), 0.18);
    background-size: 40% 100%;
    animation: ft-busy-slide 1.1s ease-in-out infinite alternate;
}

@keyframes ft-busy-slide {
    from { background-position: 0 0; }
    to { background-position: 100% 0; }
}

@media (prefers-reduced-motion: reduce) {
    .ft-busy-card::after {
        animation: none;
        background-size: 100% 100%;
    }
}

/* Su PC c'è già l'animazione sopra: niente doppione. */
body:has(#ft-busy) [data-testid="stSpinner"] {
    display: none !important;
}

/* ================================================================ report */

/* Risparmio diviso in investito e liquidità (parti dello stesso totale). */
.ft-split {
    margin: 8px 0 6px 0;
}

.ft-split-bar {
    display: flex;
    height: 6px;
    border-radius: 999px;
    overflow: hidden;
    background: rgba(148, 163, 184, 0.18);
}

.ft-split-bar span.is-invest,
.ft-split-legend i.is-invest { background: rgb(var(--ft-investment-rgb)); }
.ft-split-bar span.is-cash,
.ft-split-legend i.is-cash { background: rgba(var(--ft-income-rgb), 0.75); }

.ft-split-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 2px 12px;
    margin-top: 6px;
    font-size: 11.5px;
    font-weight: 650;
    color: var(--ft-muted);
    font-variant-numeric: tabular-nums;
}

.ft-split-legend span { white-space: nowrap; }
.ft-split-legend span.is-bad { color: rgb(var(--ft-danger-rgb)); }

.ft-split-legend i {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 3px;
    margin-right: 5px;
}

.ft-kpi-note {
    margin: 6px 0 4px 0;
    font-size: 11.5px;
    font-weight: 650;
    color: var(--ft-muted);
}

/* Scheda spese speciali del report. */
.ft-spec-table td:first-child { white-space: normal; }
.ft-spec-name { font-weight: 700; }
.ft-spec-meta {
    margin-top: 2px;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ft-muted);
}
.ft-spec-name {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    overflow-wrap: anywhere;
}

/* Anno: un mese per riga, chiuso; toccandolo si aprono le spese. */
.ft-spec-month {
    border-bottom: 1px solid var(--ft-border);
}

.ft-spec-month > summary {
    list-style: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 2px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}

.ft-spec-month > summary::-webkit-details-marker { display: none; }

.ft-spec-month > summary::before {
    content: "›";
    display: inline-block;
    width: 14px;
    margin-right: 4px;
    color: var(--ft-muted);
    transition: transform 140ms ease;
}

.ft-spec-month[open] > summary::before { transform: rotate(90deg); }

.ft-spec-month-name { flex: 1; }

.ft-spec-month-name em {
    font-style: normal;
    font-weight: 600;
    font-size: 12px;
    color: var(--ft-muted);
    margin-left: 6px;
}

.ft-spec-month .ft-cmp-scroll { padding-bottom: 8px; }

.ft-spec-year-total {
    display: flex;
    justify-content: space-between;
    padding: 12px 2px 4px 20px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}

.ft-report-kpis {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
}

.ft-report-highlights {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
}

.ft-highlight {
    padding: 16px 18px;
    border-radius: var(--ft-radius);
    background: var(--ft-panel);
    border: 1px solid var(--ft-border);
    box-shadow: var(--ft-shadow);
}

.ft-highlight-title {
    margin-top: 8px;
    font-size: 15px;
    font-weight: 750;
    line-height: 1.35;
    color: var(--ft-text);
}

.ft-highlight-copy {
    margin-top: 6px;
    font-size: 13px;
    line-height: 1.45;
    color: var(--ft-muted);
}

.ft-highlight-copy b {
    color: var(--ft-text);
    font-variant-numeric: tabular-nums;
}

.ft-cmp-scroll {
    overflow-x: auto;
}

.ft-cmp-table {
    width: 100%;
    border-collapse: collapse;
    border: 0 !important;
    font-size: 13.5px;
}

.ft-cmp-table th,
.ft-cmp-table td {
    border-left: 0 !important;
    border-right: 0 !important;
    border-top: 0 !important;
    background: transparent !important;
}

.ft-cmp-table th {
    text-align: right;
    padding: 0 8px 10px 8px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ft-subtle);
    border-bottom: 1px solid var(--ft-border-strong);
}

.ft-cmp-table th:first-child,
.ft-cmp-table td:first-child {
    text-align: left;
    padding-left: 2px;
}

.ft-cmp-table td {
    padding: 10px 8px;
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-weight: 700;
    color: var(--ft-text);
    border-bottom: 1px solid var(--ft-border);
    white-space: nowrap;
}

.ft-cmp-table tr:last-child td {
    border-bottom: 0;
}

.ft-cmp-table tr.is-total td {
    border-top: 1px solid var(--ft-border-strong);
    font-weight: 800;
}

.ft-cmp-table td.is-muted {
    color: var(--ft-muted);
    font-weight: 600;
}

.ft-cmp-table td .ft-delta {
    font-size: 11.5px;
    padding: 2px 8px;
}

.ft-cmp-cat {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
}

.ft-cmp-cat i {
    width: 8px;
    height: 8px;
    border-radius: 99px;
    display: inline-block;
}

.ft-top-list {
    display: flex;
    flex-direction: column;
}

.ft-top-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 2px;
}

.ft-top-row + .ft-top-row {
    border-top: 1px solid var(--ft-border);
}

.ft-top-rank {
    flex: 0 0 26px;
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 800;
    color: var(--ft-muted);
    background: var(--ft-raised);
}

.ft-top-body {
    flex: 1;
    min-width: 0;
}

.ft-top-title {
    font-size: 14px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.ft-top-meta {
    margin-top: 2px;
    font-size: 12px;
    color: var(--ft-muted);
}

.ft-top-amount {
    font-size: 14.5px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}

@media (max-width: 1100px) {
    .ft-report-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ft-report-highlights { grid-template-columns: 1fr; }
}

@media (max-width: 900px) {
    .ft-hero {
        grid-template-columns: 1fr;
        gap: 14px;
        padding: 24px 22px;
    }

    .ft-hero-spark-caption {
        align-self: flex-start;
    }
}

/* ================================================================ comparsa */

/* Gli elementi nuovi (cambio pagina, tendina dei filtri, riquadri) compaiono
   con una breve dissolvenza invece che di colpo. Gli elementi che restano
   tra un aggiornamento e l'altro non si rianimano: Streamlit li riusa.
   Solo opacità (niente transform: non sposta le barre fisse) e senza
   "forwards", così non copre lo sbiadimento di Streamlit. */
@keyframes ft-appear {
    from { opacity: 0; }
    to { opacity: 1; }
}

[data-testid="stMain"] [data-testid="stElementContainer"],
[data-testid="stDialog"] [data-testid="stElementContainer"] {
    animation: ft-appear 170ms ease-out backwards;
}

/* Cambio pagina (src/components/page_transition.py): la pagina vecchia si
   dissolve subito invece di restare mescolata a quella nuova. Menu del PC,
   barra in alto e barra in basso del telefono restano dove sono. */
html.ft-page-leaving [data-testid="stMain"] [data-stale="true"]:not(
    [class*="st-key-ft_mobile_tabbar"],
    [class*="st-key-ft_mobile_tabbar"] *,
    [data-testid="stColumn"]:has(.ft-navigation-anchor) *,
    :has(.ft-mtop)
) {
    opacity: 0 !important;
    transition: opacity 120ms ease-out !important;
}

/* Il contenitore dello script non occupa spazio. */
div[class*="st-key-ft_page_transition"] {
    display: none !important;
}

/* Barre di navigazione: niente dissolvenza quando si ridisegnano. */
[class*="st-key-ft_mobile_tabbar"] [data-testid="stElementContainer"],
[data-testid="stColumn"]:has(.ft-navigation-anchor) [data-testid="stElementContainer"] {
    animation: none !important;
}

/* ================================================================ scrollbar */

/* Barre di scorrimento sottili (3 px) in tutta l'app, come nei menu a
   tendina. Streamlit mette scrollbar-width/scrollbar-color su alcuni
   contenitori (es. la pagina, 10 px) e con quelle il browser ignora le
   regole ::-webkit-scrollbar: si rimettono ad auto. Le barre nascoste apposta
   (::-webkit-scrollbar { display: none }) restano nascoste. */
* {
    scrollbar-width: auto !important;
    scrollbar-color: auto !important;
}

::-webkit-scrollbar {
    width: 3px;
    height: 3px;
}

::-webkit-scrollbar-thumb {
    background: var(--ft-scrollbar);
    border-radius: 3px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

[data-testid$="VirtualDropdown"] *::-webkit-scrollbar-track,
[data-baseweb="popover"] *::-webkit-scrollbar-track {
    margin: 6px 0;
}

/* Popup: entrata animata della sola card (sale un poco crescendo e
   comparendo; trasformazione e opacità costano poco anche al telefono).
   Lo sfondo NON si anima: in Streamlit 1.65 ha già una sua animazione di
   300 ms, e una nostra sullo stesso elemento ripartiva da capo alla fine
   della sua, facendo sparire e ricomparire tutto il popup; animare la
   sfocatura, poi, pesa sul telefono. Streamlit 1.65 non anima la card.
   Selettori: card di Streamlit 1.65 (Android) e 1.58 (PC). */
[data-testid="stDialog"] > div:has(> section[role="dialog"]),
[data-testid="stDialog"] div[role="dialog"] {
    animation: ft-dialog-in 240ms cubic-bezier(0.2, 0.8, 0.2, 1) both;
}

@keyframes ft-dialog-in {
    from {
        opacity: 0;
        transform: translateY(18px) scale(0.96);
    }
}

@media (prefers-reduced-motion: reduce) {
    [data-testid="stDialog"] > div:has(> section[role="dialog"]),
    [data-testid="stDialog"] div[role="dialog"] {
        animation: none;
    }
}

/* Popup: la barra si ferma prima degli angoli arrotondati (lì non c'è contenuto). */
[data-testid="stDialog"] [role="dialog"]::-webkit-scrollbar-track {
    margin: 22px 0;
}

/* Pulsanti non disponibili: spenti in modo evidente, su tutta l'app.
   Anche quelli che aspettano un testo («ft_needs_text_»: il campo è vuoto),
   decisi dal CSS mentre si scrive, senza aspettare Python. */
.stButton > button:disabled,
[data-testid="stFormSubmitButton"] > button:disabled,
[data-testid="stDownloadButton"] button:disabled,
div[class*="st-key-ft_needs_text_"]:has(input:placeholder-shown) div[class*="st-key-ft_text_submit_"] button,
[role="dialog"]:not(:has([data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus)) .st-key-ft_save_box:has(.ft-save-idle) button:not(:focus):not(:active) {
    opacity: 0.4 !important;
    filter: grayscale(0.7);
    box-shadow: none !important;
    transform: none !important;
    pointer-events: none;
}

/* X di chiusura dei popup: piccolo cerchio morbido, uguale su PC e telefono. */
[role="dialog"] button[aria-label="Close"] {
    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    min-height: 34px !important;
    padding: 0 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    border-radius: 999px !important;
    border: 1px solid var(--ft-border) !important;
    background: var(--ft-raised) !important;
    color: var(--ft-muted) !important;
    box-shadow: none !important;
    transition: background 140ms ease, color 140ms ease, border-color 140ms ease, transform 120ms ease;
}

[role="dialog"] button[aria-label="Close"] svg {
    width: 11px !important;
    height: 11px !important;
}

[role="dialog"] button[aria-label="Close"] svg path {
    stroke-width: 1.8;
}

[role="dialog"] button[aria-label="Close"]:hover,
[role="dialog"] button[aria-label="Close"]:focus-visible {
    background: rgba(var(--ft-accent-rgb), 0.14) !important;
    border-color: rgba(var(--ft-accent-rgb), 0.45) !important;
    color: var(--ft-text) !important;
}

[role="dialog"] button[aria-label="Close"]:active {
    transform: scale(0.92);
}

/* Blocchi che compaiono dopo un tocco (page_transition.py): un po' d'aria
   quando la pagina scorre per mostrarli. */
div[class*="st-key-ft_reveal_"] {
    scroll-margin: 16px;
}

.st-key-ft_save_box [data-testid="stElementContainer"]:has(.ft-save-idle) {
    display: none;
}

/* «In uso» di tema e colori è la scelta attuale, non un pulsante spento. */
div[class*="st-key-appearance_"] .stButton > button:disabled {
    opacity: 1 !important;
    filter: none;
}
"""


# Solo PC (sul telefono le KPI hanno altezze fisse in MOBILE_REFRESH_CSS).
DESKTOP_REFRESH_CSS = r"""
/* PC: l'occhio della privacy subito accanto al titolo (non in fondo alla riga). */
.st-key-ft_title_row {
    justify-content: flex-start !important;
}

.st-key-ft_title_row > div:first-child {
    flex: 0 1 auto !important;
    width: auto !important;
}

/* Riga dei KPI: tutte le card alte come la più alta (nel report Risparmio e
   Tasso hanno la riga investito / liquidità in più). La colonna passa la sua
   altezza fino alla card. Solo la riga più interna: anche la pagina
   (menu + contenuto) è fatta di colonne. */
[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) {
    align-items: stretch !important;
}

[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) > [data-testid="stColumn"] div:has(.ft-kpi-card) {
    display: flex !important;
    flex-direction: column !important;
}

[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) > [data-testid="stColumn"] {
    align-self: stretch !important;
}

[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) > [data-testid="stColumn"] div:has(.ft-kpi-card) {
    flex: 1 1 auto !important;
}

[data-testid="stHorizontalBlock"]:has(.ft-kpi-card):not(:has([data-testid="stHorizontalBlock"] .ft-kpi-card)) .ft-kpi-card {
    flex: 1 1 auto;
    height: auto;
}
"""

MOBILE_REFRESH_CSS = r"""
/* «Torna su» sopra la barra in basso. */
.ft-to-top {
    right: calc(16px + var(--ft-scrollbar-w, 0px));
    bottom: calc(96px + env(safe-area-inset-bottom));
}

/* Filtri: «Applica filtri» prende il resto della riga (più facile da toccare). */
div[class*="_filters__actions"] {
    flex-wrap: nowrap !important;
}

div[class*="_filters__actions"] div[class*="_filters__apply_btn"] {
    flex: 1 1 auto !important;
}

div[class*="_filters__actions"] div[class*="_filters__apply_btn"] button {
    width: 100%;
    height: 44px !important;
    min-height: 44px !important;
}

div[class*="_filters__actions"] div[class*="_filters__reset_btn"] button {
    height: 44px !important;
    min-height: 44px !important;
}

/* ================================================================ telefono */

[data-testid="stAppViewContainer"] {
    background-attachment: scroll !important;
}

h1 {
    font-size: 27px !important;
}

.ft-section-title {
    font-size: 1.12rem !important;
    margin: 1.25rem 0 0.55rem 0 !important;
}

.ft-hero {
    padding: 20px 18px 16px 18px !important;
    border-radius: 22px;
    margin-top: 2px;
}

.ft-hero-value,
.ft-hero-value.is-long,
.ft-hero-value.is-huge {
    font-size: clamp(32px, 11vw, 44px) !important;
}

.ft-hero-row {
    margin-top: 12px;
}

.ft-spark {
    height: 72px;
}

/* KPI su telefono: più basse (prima 172 px), tutte uguali. */
.ft-kpi-card.ft-kpi {
    height: 116px !important;
    min-height: 116px !important;
    max-height: 116px !important;
    padding: 13px 13px 12px 13px !important;
    justify-content: flex-start !important;
    gap: 8px;
}

.ft-kpi:hover {
    transform: none;
}

/* Senza confronto (es. Movimenti, periodo "Tutto"): card più basse. */
.ft-kpi-card.ft-kpi:not(:has(.ft-delta)) {
    height: 96px !important;
    min-height: 96px !important;
    max-height: 96px !important;
}

/* Se anche una sola card del gruppo ha il confronto (es. Investimenti senza,
   le altre con), tutte restano alte uguali. */
[data-testid="stHorizontalBlock"]:has(.ft-delta) .ft-kpi-card.ft-kpi:not(:has(.ft-delta)) {
    height: 116px !important;
    min-height: 116px !important;
    max-height: 116px !important;
}

/* Report: Risparmio e Tasso hanno una riga in più (investito / liquidità):
   altezza libera, ma uguale per le due card della riga. Il secondo selettore
   vince sulla regola qui sopra quando il Tasso non ha il confronto (es. «—»):
   prima restava alto 116px accanto al Risparmio. */
.ft-kpi-card.ft-kpi.has-extra.has-extra,
[data-testid="stHorizontalBlock"]:has(.ft-delta) .ft-kpi-card.ft-kpi.has-extra {
    height: auto !important;
    min-height: 196px !important;
    max-height: none !important;
}

.ft-hero-context {
    display: none;
}

.ft-kpi-icon {
    flex-basis: 26px;
    width: 26px;
    height: 26px;
    border-radius: 9px;
    font-size: 13px;
}

.ft-kpi .ft-kicker {
    font-size: 10.5px;
    letter-spacing: 0.06em;
}

.ft-kpi-value {
    font-size: clamp(16px, 13.5cqi, 24px) !important;
}

.ft-kpi-value.is-long { font-size: clamp(15px, 11.5cqi, 21px) !important; }
.ft-kpi-value.is-huge { font-size: clamp(14px, 10cqi, 19px) !important; }

.ft-kpi .ft-delta {
    font-size: 11px;
    padding: 2px 7px;
}

.ft-info-card {
    height: 138px !important;
    min-height: 138px !important;
    max-height: 138px !important;
    padding: 13px !important;
}

.ft-info-card-value {
    margin-top: 8px !important;
    font-size: 15.5px !important;
}

.ft-info-card-amount {
    font-size: clamp(16px, 12cqi, 21px) !important;
}

.ft-info-card-sub {
    margin-top: 6px;
}

/* Card stretta: barretta sopra, scritta sotto. */
.ft-info-card-share {
    flex-direction: column;
    align-items: stretch;
    gap: 5px;
    margin-top: 9px;
    font-size: 11px;
}

.ft-info-card-share .ft-cat-track {
    flex: 0 0 5px;
}

.ft-info-card .ft-delta {
    font-size: 11px;
    padding: 2px 7px;
}

.ft-info-card-footer {
    font-size: 11px;
    white-space: normal;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.ft-cat-row {
    padding: 8px 2px;
}

.ft-report-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
}

.ft-report-highlights {
    grid-template-columns: 1fr;
    gap: 10px;
}

div[class*="st-key-ft_report_card"] {
    padding: 14px 12px 10px 12px !important;
}

/* Tabella categorie del report: entra nello schermo senza scorrere di lato.
   Il nome della categoria può andare a capo, i numeri restano su una riga. */
.ft-cmp-table {
    font-size: 12.5px;
}

.ft-cmp-table th {
    padding: 0 4px 8px 4px;
    font-size: 10px;
    letter-spacing: 0.04em;
}

.ft-cmp-table td {
    padding: 9px 4px;
}

.ft-cmp-table td:first-child {
    white-space: normal;
    line-height: 1.25;
}

.ft-cmp-cat {
    gap: 5px;
}

.ft-cmp-cat i {
    display: none;
}

.ft-cmp-table td .ft-delta {
    font-size: 11px;
    padding: 2px 6px;
}

/* ---- Barra in basso: fluttuante, a pillola, solo icone (come Instagram) ---- */

.st-key-ft_mobile_tabbar {
    left: 14px !important;
    /* Allineata alle card anche con la barra di scorrimento (page_transition.py). */
    right: calc(14px + var(--ft-scrollbar-w, 0px)) !important;
    bottom: calc(12px + env(safe-area-inset-bottom)) !important;
    gap: 0 !important;
    padding: 6px !important;
    border: 1px solid var(--ft-border) !important;
    border-radius: 999px !important;
    background: var(--ft-panel-solid) !important;
    box-shadow: 0 14px 34px -12px rgba(0, 0, 0, 0.5) !important;
}

/* Vetro smerigliato: ciò che scorre sotto si intravede sfocato. È piccola,
   quindi costa poco (le altre sfocature sul telefono sono spente, mobile.py).
   Senza supporto alla sfocatura resta la barra piena qui sopra. */
@supports ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    .st-key-ft_mobile_tabbar {
        background: color-mix(in srgb, var(--ft-panel-solid) 68%, transparent) !important;
        -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
        backdrop-filter: blur(18px) saturate(160%) !important;
    }
}


.st-key-ft_mobile_tabbar [data-testid="stPageLink"] a {
    min-height: 50px !important;
    padding: 0 !important;
    border-radius: 999px !important;
}

/* Etichette nascoste alla vista (restano per chi usa il lettore di schermo). */
.st-key-ft_mobile_tabbar [data-testid="stMarkdownContainer"] {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    clip: rect(0 0 0 0) !important;
    white-space: nowrap !important;
}

.st-key-ft_mobile_tabbar [data-testid="stIconMaterial"] {
    font-size: 27px !important;
    line-height: 1 !important;
    margin: 0 !important;
    color: var(--ft-nav-text) !important;
}

/* Menu a tendina: l'elenco non deve mai essere più alto del riquadro che lo
   contiene. Quando sotto il campo c'è poco spazio (es. Categoria nella
   modifica di un movimento) il riquadro si accorcia e prima le ultime voci
   (Anticipi & Recuperi, Altro) restavano tagliate fuori e irraggiungibili. */
[data-testid$="VirtualDropdown"] {
    display: flex !important;
    flex-direction: column !important;
}

[data-testid$="VirtualDropdown"] > [role="listbox"] {
    flex: 1 1 auto !important;
    min-height: 0 !important;
}

/* Filtri della Home nel riquadro richiudibile. */
div[data-testid="stExpander"] summary {
    padding-top: 12px !important;
    padding-bottom: 12px !important;
}

/* Barra in basso fluttuante: un blocco portato in vista non deve finirci sotto. */
[data-testid="stMain"] div[class*="st-key-ft_reveal_"] {
    scroll-margin-bottom: 110px;
}

/* Impostazioni › Aspetto: l'anteprima stava stretta sul telefono (etichetta
   del tema tagliata a destra, importi spezzati su due righe). */
.ft-appearance-hero {
    padding: 16px 14px 14px 14px !important;
}

.ft-appearance-hero-top {
    flex-wrap: wrap;
    gap: 8px 10px;
    margin-bottom: 12px;
}

.ft-appearance-brand {
    font-size: 1.3rem;
}

.ft-appearance-kpis {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
}

.ft-appearance-kpi {
    min-width: 0;
    padding: 10px 10px;
}

.ft-appearance-kpi-value {
    font-size: 0.98rem;
    white-space: nowrap;
}
"""
