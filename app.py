import numpy as np
import numpy_financial as npf
import plotly.graph_objects as go
import streamlit as st

# ── Bloomberg terminal theme ────────────────────────────────────────────────
BG = "#0D0D0D"
ACCENT = "#E8631A"
TEXT = "#FFFFFF"
MUTED = "#888888"
CARD = "#1A1A1A"
BORDER = "#2A2A2A"

PPY_DEFAULT = 12

PMT_CONTRIB = "Contribution (Adding Money)"
PMT_WITHDRAW = "Withdrawal (Taking Money Out)"

PMT_FIELD_NOTE_CONTRIB = (
    '<p class="field-note">'
    "Contributions are treated as negative cash flows — money invested each period "
    "(standard finance convention)."
    "</p>"
)
PMT_FIELD_NOTE_WITHDRAW = (
    '<p class="field-note">'
    "Withdrawals are treated as positive cash flows — money taken out each period "
    "(standard finance convention)."
    "</p>"
)

st.set_page_config(
    page_title="Financial Calculator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {BG};
        color: {TEXT};
    }}
    [data-testid="stSidebar"] {{
        background-color: {CARD};
        border-right: 1px solid {BORDER};
    }}
    [data-testid="stSidebar"] * {{
        color: {TEXT} !important;
    }}
    h1, h2, h3, h4, p, label, span {{
        color: {TEXT} !important;
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background-color: {CARD};
        border-radius: 6px;
        padding: 4px;
        border: 1px solid {BORDER};
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent;
        color: {MUTED};
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 8px 16px;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {ACCENT} !important;
        color: {TEXT} !important;
    }}
    .result-hero {{
        font-size: 3rem;
        font-weight: 700;
        color: {ACCENT};
        line-height: 1.1;
        margin: 0.5rem 0;
    }}
    .result-caption {{
        font-size: 1.1rem;
        color: {MUTED};
        margin-bottom: 1.5rem;
    }}
    .excel-box {{
        background-color: {CARD};
        border: 2px solid {ACCENT};
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        font-family: 'Courier New', monospace;
        font-size: 1.1rem;
        color: {ACCENT};
        margin: 1rem 0;
        word-break: break-all;
    }}
    .param-row {{
        display: flex;
        gap: 0.5rem;
        margin: 0.3rem 0;
        font-size: 0.9rem;
        color: {MUTED};
    }}
    .param-label {{
        color: {ACCENT};
        font-weight: 600;
        min-width: 80px;
    }}
    .summary-box {{
        background-color: {CARD};
        border-left: 4px solid {ACCENT};
        padding: 1rem 1.2rem;
        border-radius: 0 6px 6px 0;
        margin-top: 1.5rem;
        font-size: 0.95rem;
        line-height: 1.6;
        color: #CCCCCC;
    }}
    .hero-subtitle {{
        color: #8b949e !important;
        font-size: 1rem;
        margin: -0.5rem 0 1rem 0;
        letter-spacing: 0.02em;
    }}
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextInput"] input {{
        background-color: {CARD} !important;
        color: {TEXT} !important;
        border: 1px solid {BORDER} !important;
    }}
    div[data-testid="stMetric"] {{
        background-color: {CARD};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 0.5rem;
    }}
    .field-note {{
        color: {MUTED};
        font-size: 0.8rem;
        margin: -0.75rem 0 0.5rem 0;
        line-height: 1.4;
    }}
    .pmt-toggle-label {{
        color: {MUTED};
        font-size: 0.82rem;
        font-weight: 600;
        margin: 0.25rem 0 0.35rem 0;
        letter-spacing: 0.02em;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] {{
        border: 2px solid {ACCENT} !important;
        border-radius: 8px !important;
        padding: 4px !important;
        display: flex !important;
        gap: 4px !important;
        background-color: {CARD} !important;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] > label {{
        border-radius: 6px !important;
        border: 1px solid {BORDER} !important;
        padding: 0.45rem 0.75rem !important;
        margin: 0 !important;
        flex: 1;
        justify-content: center;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] > label:nth-child(1) {{
        background-color: rgba(76, 175, 80, 0.12) !important;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] > label:nth-child(2) {{
        background-color: rgba(244, 67, 54, 0.12) !important;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] > label:nth-child(1):has(input:checked) {{
        background-color: rgba(76, 175, 80, 0.38) !important;
        border-color: #4CAF50 !important;
        box-shadow: inset 0 0 0 1px #4CAF50;
    }}
    div[data-testid="stRadio"] [role="radiogroup"] > label:nth-child(2):has(input:checked) {{
        background-color: rgba(244, 67, 54, 0.38) !important;
        border-color: #F44336 !important;
        box-shadow: inset 0 0 0 1px #F44336;
    }}
    .scenario-card {{
        border-radius: 10px;
        padding: 1.25rem 1.4rem;
        margin-top: 0.5rem;
        border: 2px solid {BORDER};
        min-height: 140px;
    }}
    .scenario-contrib {{
        background: linear-gradient(135deg, rgba(76, 175, 80, 0.14) 0%, {CARD} 100%);
        border-color: rgba(76, 175, 80, 0.55);
    }}
    .scenario-withdraw {{
        background: linear-gradient(135deg, rgba(244, 67, 54, 0.14) 0%, {CARD} 100%);
        border-color: rgba(244, 67, 54, 0.55);
    }}
    .scenario-title {{
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
        margin-bottom: 0.6rem;
    }}
    .scenario-contrib .scenario-title {{ color: #4CAF50; }}
    .scenario-withdraw .scenario-title {{ color: #F44336; }}
    .scenario-value {{
        font-size: 2rem;
        font-weight: 700;
        color: {ACCENT};
        line-height: 1.1;
        margin: 0.35rem 0;
    }}
    .scenario-caption {{
        color: {MUTED};
        font-size: 0.9rem;
        line-height: 1.45;
        margin: 0;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_currency(value: float) -> str:
    return f"${abs(value):,.2f}"


def fmt_signed_currency(value: float) -> str:
    sign = "−" if value < 0 else ""
    return f"{sign}${abs(value):,.2f}"


def fmt_nper_periods(result: float, ppy: int) -> tuple[str, str]:
    if not np.isfinite(result) or result <= 0:
        return (
            "Not achievable",
            "This combination cannot reach the goal — withdrawals deplete the balance.",
        )
    periods = int(np.ceil(result))
    years = safe_div(periods, ppy)
    return (
        f"{periods:,} periods ({years:.1f} years)",
        f"Time to Goal (N) over {periods:,} periods at this payment level.",
    )


def fmt_pct(value: float) -> str:
    return f"{value:.4f}%"


def effective_ppy(ppy: int) -> int:
    return PPY_DEFAULT if ppy <= 0 else ppy


def cash_out(amount: float) -> float:
    """Money paid or invested — negative in Excel / TVM convention."""
    return -abs(amount)


def cash_in(amount: float) -> float:
    """Money received — positive in Excel / TVM convention."""
    return abs(amount)


def periodic_rate(annual_pct: float, ppy: int) -> float:
    ppy = effective_ppy(ppy)
    return annual_pct / 100 / ppy


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    return numerator / denominator if denominator else default


def parse_num(raw: str, as_int: bool = False) -> float | int:
    if raw is None or str(raw).strip() == "":
        return 0 if as_int else 0.0
    try:
        val = float(str(raw).strip().replace(",", ""))
        return int(val) if as_int else val
    except ValueError:
        return 0 if as_int else 0.0


def flex_input(
    label: str,
    *,
    default: float | int = 0,
    key: str,
    help: str | None = None,
    as_int: bool = False,
    int_fallback: int | None = None,
) -> float | int:
    if key not in st.session_state:
        if default == 0:
            st.session_state[key] = ""
        elif as_int:
            st.session_state[key] = str(int(default))
        else:
            st.session_state[key] = str(default)
    st.text_input(label, key=key, help=help, placeholder="0")
    val = parse_num(st.session_state[key], as_int=as_int)
    if as_int and int_fallback is not None and int(val) <= 0:
        return int_fallback
    return val


def is_contribution(mode: str) -> bool:
    return PMT_CONTRIB in mode


def pmt_signed(amount: float, mode: str) -> float:
    """Contribution → negative (invested); Withdrawal → positive (taken out)."""
    return cash_out(amount) if is_contribution(mode) else cash_in(amount)


def show_pmt_direction_toggle(key: str) -> str:
    st.markdown('<p class="pmt-toggle-label">Periodic Payment (PMT) Direction</p>', unsafe_allow_html=True)
    return st.radio(
        "Periodic Payment (PMT) Direction",
        [PMT_CONTRIB, PMT_WITHDRAW],
        key=key,
        horizontal=True,
        label_visibility="collapsed",
    )


def show_pmt_note(mode: str) -> None:
    note = PMT_FIELD_NOTE_CONTRIB if is_contribution(mode) else PMT_FIELD_NOTE_WITHDRAW
    st.markdown(note, unsafe_allow_html=True)


def show_dual_scenarios(
    contrib_value: str,
    contrib_caption: str,
    withdraw_value: str,
    withdraw_caption: str,
) -> None:
    st.markdown("#### Compare Contribution vs Withdrawal")
    col_c, col_w = st.columns(2)
    with col_c:
        st.markdown(
            f'<div class="scenario-card scenario-contrib">'
            f'<div class="scenario-title">Contribution Mode</div>'
            f'<div class="scenario-value">{contrib_value}</div>'
            f'<p class="scenario-caption">{contrib_caption}</p>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with col_w:
        st.markdown(
            f'<div class="scenario-card scenario-withdraw">'
            f'<div class="scenario-title">Withdrawal Mode</div>'
            f'<div class="scenario-value">{withdraw_value}</div>'
            f'<p class="scenario-caption">{withdraw_caption}</p>'
            f"</div>",
            unsafe_allow_html=True,
        )


def dark_chart(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(color=TEXT, size=16)),
        paper_bgcolor=BG,
        plot_bgcolor=CARD,
        font=dict(color=TEXT),
        xaxis=dict(gridcolor=BORDER, linecolor=BORDER, title_font=dict(color=MUTED)),
        yaxis=dict(gridcolor=BORDER, linecolor=BORDER, title_font=dict(color=MUTED)),
        legend=dict(bgcolor=CARD, bordercolor=BORDER),
        margin=dict(l=40, r=20, t=50, b=40),
        hovermode="x unified",
    )
    return fig


def show_result(value_str: str, caption: str):
    st.markdown(f'<div class="result-hero">{value_str}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="result-caption">{caption}</div>', unsafe_allow_html=True)


def show_excel(formula: str, params: list[tuple[str, str]]):
    st.markdown("#### Excel Formula")
    st.markdown(f'<div class="excel-box">{formula}</div>', unsafe_allow_html=True)
    for label, explanation in params:
        st.markdown(
            f'<div class="param-row">'
            f'<span class="param-label">{label}</span>'
            f'<span>{explanation}</span></div>',
            unsafe_allow_html=True,
        )


def show_summary(text: str):
    st.markdown("#### Summary")
    st.markdown(f'<div class="summary-box">{text}</div>', unsafe_allow_html=True)


def fv_growth_chart(
    pv: float, pmt_signed_val: float, rate_pct: float, n: int, ppy: int
) -> go.Figure:
    ppy = effective_ppy(ppy)
    r = periodic_rate(rate_pct, ppy)
    pv_s = cash_out(pv)
    periods = np.arange(0, n + 1)
    values = [npf.fv(r, int(t), pmt_signed_val, pv_s) for t in periods]
    years = periods / ppy
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=values,
            mode="lines",
            name="Future Value (FV)",
            line=dict(color=ACCENT, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(232, 99, 26, 0.1)",
        )
    )
    fig.update_xaxes(title_text="Years")
    fig.update_yaxes(title_text="Value ($)", tickformat="$,.0f")
    return dark_chart(fig, "Future Value (FV) Growth Over Time")


def amortization_chart(pv: float, pmt: float, rate_pct: float, n: int, ppy: int) -> go.Figure:
    ppy = effective_ppy(ppy)
    r = periodic_rate(rate_pct, ppy)
    balance = cash_in(pv)
    payment = abs(pmt)
    periods = []
    balances = []
    principals = []
    interests = []
    for t in range(n + 1):
        periods.append(safe_div(t, ppy))
        balances.append(max(balance, 0))
        if t < n and balance > 0:
            interest = balance * r
            principal = min(payment - interest, balance)
            interests.append(interest)
            principals.append(principal)
            balance -= principal
        elif t < n:
            interests.append(0)
            principals.append(0)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=balances,
            mode="lines",
            name="Remaining Balance",
            line=dict(color=ACCENT, width=2.5),
        )
    )
    fig.update_xaxes(title_text="Years")
    fig.update_yaxes(title_text="Balance ($)", tickformat="$,.0f")
    return dark_chart(fig, "Loan Balance Over Time (Amortization)")


def balance_progress_chart(
    pv: float, pmt_signed_val: float, rate_pct: float, n: int, ppy: int, label: str
) -> go.Figure:
    ppy = effective_ppy(ppy)
    r = periodic_rate(rate_pct, ppy)
    pv_s = cash_out(pv)
    periods = list(range(n + 1))
    values = [npf.fv(r, t, pmt_signed_val, pv_s) for t in periods]

    years = [safe_div(p, ppy) for p in periods]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=values,
            mode="lines",
            name=label,
            line=dict(color=ACCENT, width=2.5),
        )
    )
    fig.update_xaxes(title_text="Years")
    fig.update_yaxes(title_text="Value ($)", tickformat="$,.0f")
    return dark_chart(fig, label)


def rate_convergence_chart(
    pv: float,
    pmt_amount: float,
    fv: float,
    n: int,
    solved_rate: float,
    ppy: int,
    pmt_signed_val: float | None = None,
):
    ppy = effective_ppy(ppy)
    pmt_s = pmt_signed_val if pmt_signed_val is not None else cash_out(pmt_amount)
    test_rates = np.linspace(0.1, max(solved_rate * 2, 15), 50)
    fv_at_rate = []
    for ann in test_rates:
        r = periodic_rate(ann, ppy)
        val = npf.fv(r, n, pmt_s, cash_in(pv)) - cash_in(fv)
        fv_at_rate.append(val)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=test_rates,
            y=fv_at_rate,
            mode="lines",
            name="Future Value (FV) at Rate",
            line=dict(color=ACCENT, width=2),
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=MUTED, annotation_text="Target balance")
    fig.add_vline(x=solved_rate, line_dash="dash", line_color="#4CAF50", annotation_text="Solved I/Y")
    fig.update_xaxes(title_text="Annual Interest Rate (I/Y) %")
    fig.update_yaxes(title_text="Future Value (FV) ($)", tickformat="$,.0f")
    return dark_chart(fig, "How Future Value (FV) Changes with Interest Rate (I/Y)")


def nper_progress_chart(
    pv: float, pmt_signed_val: float, fv: float, rate_pct: float, solved_n: int, ppy: int
):
    ppy = effective_ppy(ppy)
    r = periodic_rate(rate_pct, ppy)
    pv_s = cash_out(pv)
    max_n = max(solved_n + 12, int(solved_n * 1.5), 1)
    periods = list(range(0, max_n + 1))
    values = [npf.fv(r, t, pmt_signed_val, pv_s) for t in periods]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[safe_div(p, ppy) for p in periods],
            y=values,
            mode="lines",
            name="Account Value",
            line=dict(color=ACCENT, width=2.5),
        )
    )
    target = cash_in(fv)
    fig.add_hline(
        y=target,
        line_dash="dash",
        line_color="#4CAF50",
        annotation_text=f"Goal: {fmt_currency(target)}",
    )
    fig.update_xaxes(title_text="Years")
    fig.update_yaxes(title_text="Value ($)", tickformat="$,.0f")
    return dark_chart(fig, "Progress Toward Your Goal Over Time")


# ── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## About This Calculator")
    st.write(
        "A professional Time Value of Money (TVM) toolkit styled like a "
        "Bloomberg terminal. Each mode solves one piece of the investment puzzle."
    )
    st.markdown("---")
    st.markdown("### Future Value (FV)")
    st.write(
        'Answers: "How much will I have?" Use it to project retirement savings, '
        "college funds, or investment growth. Example: You invest $20,000 today and "
        "add $500 per month at 7% for 30 years. FV tells you your nest egg at retirement."
    )
    st.markdown("### Periodic Payment (PMT)")
    st.write(
        'Answers: "What do I pay each period?" Essential for mortgages, car loans, '
        "and any fixed-payment debt. Example: A $300,000 mortgage at 6.5% over "
        "30 years. PMT gives your monthly payment."
    )
    st.markdown("### Interest Rate (I/Y)")
    st.write(
        'Answers: "What return am I actually getting?" Find the rate that connects '
        "your inputs to a known outcome. Example: You borrowed $25,000 and pay "
        "$450 per month for 5 years. I/Y reveals your true annual interest cost."
    )
    st.markdown("### Time to Goal (N)")
    st.write(
        'Answers: "How long until I reach my target?" Plan debt payoff timelines '
        "or savings milestones. Example: You have $10,000 saved, add $400 per month "
        "at 5% to reach $50,000. N tells you how many months it takes."
    )
    st.markdown("### Present Value (PV)")
    st.write(
        'Answers: "What is it worth today?" Discount future cash flows for bonds, '
        "annuities, and business valuations. Example: You need $100,000 in 10 years "
        "at 6%. PV tells you how much to invest today."
    )

# ── Header ──────────────────────────────────────────────────────────────────
st.markdown("# Financial Calculator")
st.markdown(
    '<p class="hero-subtitle">Built by Matyas Szabo · MBA Business Analytics · '
    "Florida International University</p>",
    unsafe_allow_html=True,
)
st.markdown(
    '<p style="color:#888888; margin-top:-0.5rem;">'
    "Professional Time Value of Money (TVM) tools — Bloomberg terminal style"
    "</p>",
    unsafe_allow_html=True,
)

tab_fv, tab_pmt, tab_rate, tab_n, tab_pv = st.tabs(
    [
        "Future Value (FV)",
        "Periodic Payment (PMT)",
        "Interest Rate (I/Y)",
        "Time to Goal (N)",
        "Present Value (PV)",
    ]
)

# ── Future Value (FV) ─────────────────────────────────────────────────────────
with tab_fv:
    st.markdown("### Future Value (FV) Calculator")
    st.markdown("Calculate how much your money will grow to over time.")

    c1, c2, c3 = st.columns(3)
    with c1:
        fv_pv = flex_input(
            "Present Value (PV) — Starting Amount ($)",
            default=20000.0,
            help=(
                "The lump sum you invest today. "
                "Example: $20,000 already sitting in your brokerage account."
            ),
            key="fv_pv",
        )
        fv_direction = show_pmt_direction_toggle("fv_pmt_dir")
        fv_pmt = flex_input(
            "Periodic Payment (PMT) — Amount per Period ($)",
            default=500.0,
            help=(
                "The dollar amount per period — direction set by the toggle above. "
                "Example: $500 auto-deposited or withdrawn each month."
            ),
            key="fv_pmt",
        )
        show_pmt_note(fv_direction)
    with c2:
        fv_rate = flex_input(
            "Annual Interest Rate (I/Y) (%)",
            default=7.0,
            help=(
                "The yearly return you expect, before taxes. "
                "Example: 7% is a common long-term stock market average."
            ),
            key="fv_rate",
        )
        fv_ppy = flex_input(
            "Compounding Periods per Year",
            default=12,
            help=(
                "How often interest is calculated. "
                "12 = monthly compounding (most common for savings and loans). "
                "Defaults to 12 if left blank."
            ),
            key="fv_ppy",
            as_int=True,
            int_fallback=PPY_DEFAULT,
        )
    with c3:
        fv_n = flex_input(
            "Number of Periods (N)",
            default=360,
            help=(
                "Total payment periods. "
                "Example: 360 periods at monthly compounding = 30 years."
            ),
            key="fv_n",
            as_int=True,
        )

    fv_ppy_eff = effective_ppy(int(fv_ppy))
    fv_r = periodic_rate(fv_rate, fv_ppy_eff)
    fv_pv_s = cash_out(fv_pv)
    fv_pmt_s = pmt_signed(fv_pmt, fv_direction)
    fv_pmt_contrib = cash_out(fv_pmt)
    fv_pmt_withdraw = cash_in(fv_pmt)
    fv_result = npf.fv(fv_r, fv_n, fv_pmt_s, fv_pv_s)
    fv_result_contrib = npf.fv(fv_r, fv_n, fv_pmt_contrib, fv_pv_s)
    fv_result_withdraw = npf.fv(fv_r, fv_n, fv_pmt_withdraw, fv_pv_s)
    fv_years = safe_div(fv_n, fv_ppy_eff)
    fv_pmt_excel = fv_pmt_contrib if is_contribution(fv_direction) else fv_pmt_withdraw
    fv_mode_label = "adding" if is_contribution(fv_direction) else "withdrawing"

    st.markdown("---")
    show_result(
        fmt_signed_currency(fv_result),
        f"Future Value (FV) after {fv_years:.1f} years ({fv_n:,} periods) "
        f"at {fv_rate}% Annual Interest Rate (I/Y) while {fv_mode_label} "
        f"{fmt_currency(fv_pmt)} per period.",
    )
    show_dual_scenarios(
        fmt_signed_currency(fv_result_contrib),
        f"Adding {fmt_currency(fv_pmt)} each period grows your balance to this Future Value (FV).",
        fmt_signed_currency(fv_result_withdraw),
        f"Withdrawing {fmt_currency(fv_pmt)} each period leaves this Future Value (FV) remaining.",
    )
    st.plotly_chart(
        fv_growth_chart(fv_pv, fv_pmt_s, fv_rate, fv_n, fv_ppy_eff),
        use_container_width=True,
    )
    rate_str = f"{fv_rate}%/{fv_ppy_eff}"
    show_excel(
        f"=FV({rate_str}, {fv_n}, {fv_pmt_excel:,.0f}, -{abs(fv_pv):,.0f})",
        [
            (f"{rate_str}", "Periodic interest rate — Annual Interest Rate (I/Y) divided by compounding periods"),
            (f"{fv_n}", "Number of Periods (N) — total compounding periods"),
            (
                f"{fv_pmt_excel:,.0f}",
                "Periodic Payment (PMT) — negative when contributing, positive when withdrawing",
            ),
            (f"-{abs(fv_pv):,.0f}", "Present Value (PV) — negative because it's money you invest today"),
        ],
    )
    total_contributed = abs(fv_pv) + (abs(fv_pmt) * fv_n if is_contribution(fv_direction) else 0)
    interest_earned = fv_result - (abs(fv_pv) + (abs(fv_pmt) * fv_n if is_contribution(fv_direction) else -abs(fv_pmt) * fv_n))
    show_summary(
        f"You start with <b>{fmt_currency(fv_pv)}</b> and "
        f"{'contribute' if is_contribution(fv_direction) else 'withdraw'} "
        f"<b>{fmt_currency(fv_pmt)}</b> every period for <b>{fv_years:.0f} years</b> "
        f"({fv_n:,} periods) at <b>{fv_rate}%</b> Annual Interest Rate (I/Y). "
        f"Your Future Value (FV) is <b>{fmt_currency(fv_result)}</b>. "
        f"Compare both modes above to see the difference between adding vs taking out "
        f"{fmt_currency(fv_pmt)} per period."
    )

# ── Periodic Payment (PMT) ────────────────────────────────────────────────────
with tab_pmt:
    st.markdown("### Periodic Payment (PMT) Calculator")
    st.markdown("Calculate the fixed payment for a loan or investment plan.")

    c1, c2, c3 = st.columns(3)
    with c1:
        pmt_pv = flex_input(
            "Present Value (PV) — Loan Amount ($)",
            default=300000.0,
            help=(
                "The principal borrowed or invested. "
                "Example: $300,000 mortgage on a new home."
            ),
            key="pmt_pv",
        )
        pmt_fv = flex_input(
            "Future Value (FV) — Balloon / Target ($)",
            default=0.0,
            help=(
                "Amount still owed at the end. "
                "Set to $0 for a fully paid-off loan. "
                "Example: $0 for a standard 30-year mortgage."
            ),
            key="pmt_fv",
        )
    with c2:
        pmt_rate = flex_input(
            "Annual Interest Rate (I/Y) (%)",
            default=6.5,
            help=(
                "The yearly interest rate on the loan. "
                "Example: 6.5% on a 30-year fixed mortgage."
            ),
            key="pmt_rate",
        )
        pmt_ppy = flex_input(
            "Payments per Year",
            default=12,
            help=(
                "How often you make payments. "
                "12 = monthly (standard for mortgages and car loans). "
                "Defaults to 12 if left blank."
            ),
            key="pmt_ppy",
            as_int=True,
            int_fallback=PPY_DEFAULT,
        )
    with c3:
        pmt_direction = show_pmt_direction_toggle("pmt_dir")
        pmt_scenario_amt = flex_input(
            "Periodic Payment (PMT) — Amount ($)",
            default=0.0,
            help=(
                "Dollar amount per period for scenario comparison. "
                "Leave blank to use the calculated payment shown in the result."
            ),
            key="pmt_scenario_amt",
        )
        show_pmt_note(pmt_direction)
        pmt_n = flex_input(
            "Number of Periods (N)",
            default=360,
            help=(
                "Total number of payments. "
                "Example: 360 monthly payments = 30-year loan."
            ),
            key="pmt_n",
            as_int=True,
        )

    pmt_ppy_eff = effective_ppy(int(pmt_ppy))
    pmt_r = periodic_rate(pmt_rate, pmt_ppy_eff)
    pmt_result = -npf.pmt(pmt_r, pmt_n, cash_in(pmt_pv), cash_out(pmt_fv))
    pmt_years = safe_div(pmt_n, pmt_ppy_eff)
    cmp_amt = abs(pmt_scenario_amt) if pmt_scenario_amt else pmt_result
    pmt_fv_contrib = npf.fv(pmt_r, pmt_n, cash_out(cmp_amt), cash_out(pmt_pv))
    pmt_fv_withdraw = npf.fv(pmt_r, pmt_n, cash_in(cmp_amt), cash_out(pmt_pv))
    total_paid = pmt_result * pmt_n + pmt_fv
    total_interest = total_paid - pmt_pv

    st.markdown("---")
    show_result(
        fmt_currency(pmt_result),
        f"Periodic Payment (PMT) required each period for {pmt_years:.1f} years "
        f"({pmt_n:,} payments) at {pmt_rate}% Annual Interest Rate (I/Y).",
    )
    show_dual_scenarios(
        fmt_signed_currency(pmt_fv_contrib),
        f"If you add {fmt_currency(cmp_amt)} per period, your ending Future Value (FV) is shown here.",
        fmt_signed_currency(pmt_fv_withdraw),
        f"If you withdraw {fmt_currency(cmp_amt)} per period, your ending Future Value (FV) is shown here.",
    )
    st.plotly_chart(
        amortization_chart(pmt_pv, pmt_result, pmt_rate, pmt_n, pmt_ppy_eff),
        use_container_width=True,
    )
    rate_str = f"{pmt_rate}%/{pmt_ppy_eff}"
    show_excel(
        f"=PMT({rate_str}, {pmt_n}, {abs(pmt_pv):,.0f}, {cash_out(pmt_fv):,.0f})",
        [
            (f"{rate_str}", "Periodic interest rate — Annual Interest Rate (I/Y) divided by payments per year"),
            (f"{pmt_n}", "Number of Periods (N) — total number of payments"),
            (f"{abs(pmt_pv):,.0f}", "Present Value (PV) — the loan amount (positive = money you receive)"),
            (f"{cash_out(pmt_fv):,.0f}", "Future Value (FV) — remaining balance at end ($0 = fully paid)"),
        ],
    )
    show_summary(
        f"You borrow <b>{fmt_currency(pmt_pv)}</b> at <b>{pmt_rate}%</b> Annual Interest Rate (I/Y) "
        f"and repay it over <b>{pmt_years:.0f} years</b> ({pmt_n:,} payments). "
        f"Each Periodic Payment (PMT) is <b>{fmt_currency(pmt_result)}</b>. "
        f"Over the life of the loan you pay <b>{fmt_currency(total_paid)}</b> total, "
        f"of which <b>{fmt_currency(total_interest)}</b> is interest — "
        f"the cost of borrowing the money."
    )

# ── Interest Rate (I/Y) ───────────────────────────────────────────────────────
with tab_rate:
    st.markdown("### Interest Rate (I/Y) Calculator")
    st.markdown("Find the annual rate that connects your known inputs to a target outcome.")

    c1, c2, c3 = st.columns(3)
    with c1:
        rate_pv = flex_input(
            "Present Value (PV) — Starting Amount ($)",
            default=25000.0,
            help=(
                "The initial principal. "
                "Example: $25,000 car loan principal."
            ),
            key="rate_pv",
        )
        rate_direction = show_pmt_direction_toggle("rate_pmt_dir")
        rate_pmt = flex_input(
            "Periodic Payment (PMT) — Amount per Period ($)",
            default=450.0,
            help=(
                "The fixed payment each period — direction set by the toggle above. "
                "Example: $450 monthly car payment or withdrawal."
            ),
            key="rate_pmt",
        )
        show_pmt_note(rate_direction)
    with c2:
        rate_fv = flex_input(
            "Future Value (FV) — Ending Balance ($)",
            default=0.0,
            help=(
                "What remains at the end. "
                "$0 means the loan is fully paid off. "
                "Example: $0 after 5 years of car payments."
            ),
            key="rate_fv",
        )
        rate_ppy = flex_input(
            "Payments per Year",
            default=12,
            help=(
                "Payment frequency. "
                "12 = monthly payments. Defaults to 12 if left blank."
            ),
            key="rate_ppy",
            as_int=True,
            int_fallback=PPY_DEFAULT,
        )
    with c3:
        rate_n = flex_input(
            "Number of Periods (N)",
            default=60,
            help=(
                "Total number of payments. "
                "Example: 60 monthly payments = 5-year car loan."
            ),
            key="rate_n",
            as_int=True,
        )

    rate_ppy_eff = effective_ppy(int(rate_ppy))
    rate_pmt_s = pmt_signed(rate_pmt, rate_direction)
    rate_pmt_contrib = cash_out(rate_pmt)
    rate_pmt_withdraw = cash_in(rate_pmt)
    try:
        rate_periodic = npf.rate(rate_n, rate_pmt_s, cash_in(rate_pv), cash_out(rate_fv))
        rate_annual = rate_periodic * rate_ppy_eff * 100
        rate_valid = np.isfinite(rate_annual) and rate_annual >= 0
        rate_periodic_contrib = npf.rate(rate_n, rate_pmt_contrib, cash_in(rate_pv), cash_out(rate_fv))
        rate_annual_contrib = rate_periodic_contrib * rate_ppy_eff * 100
        rate_periodic_withdraw = npf.rate(rate_n, rate_pmt_withdraw, cash_in(rate_pv), cash_out(rate_fv))
        rate_annual_withdraw = rate_periodic_withdraw * rate_ppy_eff * 100
    except Exception:
        rate_valid = False
        rate_annual = 0.0
        rate_annual_contrib = 0.0
        rate_annual_withdraw = 0.0

    st.markdown("---")
    if rate_valid:
        rate_mode_label = "paying" if is_contribution(rate_direction) else "receiving"
        show_result(
            fmt_pct(rate_annual),
            f"Annual Interest Rate (I/Y) when {rate_mode_label} "
            f"{fmt_currency(rate_pmt)} per period over "
            f"{safe_div(rate_n, rate_ppy_eff):.1f} years ({rate_n:,} periods).",
        )
        show_dual_scenarios(
            fmt_pct(rate_annual_contrib) if np.isfinite(rate_annual_contrib) else "N/A",
            f"Interest Rate (I/Y) if you add {fmt_currency(rate_pmt)} each period.",
            fmt_pct(rate_annual_withdraw) if np.isfinite(rate_annual_withdraw) else "N/A",
            f"Interest Rate (I/Y) if you take out {fmt_currency(rate_pmt)} each period.",
        )
        st.plotly_chart(
            rate_convergence_chart(
                rate_pv, rate_pmt, rate_fv, rate_n, rate_annual, rate_ppy_eff, rate_pmt_s
            ),
            use_container_width=True,
        )
        rate_str = f"{rate_annual:.4f}%/{rate_ppy_eff}"
        rate_pmt_excel = rate_pmt_contrib if is_contribution(rate_direction) else rate_pmt_withdraw
        show_excel(
            f"=RATE({rate_n}, {rate_pmt_excel:,.0f}, {abs(rate_pv):,.0f}, {cash_out(rate_fv):,.0f})*{rate_ppy_eff}",
            [
                (f"{rate_n}", "Number of Periods (N) — total payment periods"),
                (
                    f"{rate_pmt_excel:,.0f}",
                    "Periodic Payment (PMT) — negative when contributing, positive when withdrawing",
                ),
                (f"{abs(rate_pv):,.0f}", "Present Value (PV) — loan amount received"),
                (f"{cash_out(rate_fv):,.0f}", "Future Value (FV) — remaining balance ($0 = paid off)"),
                (f"*{rate_ppy_eff}", "Multiply by payments per year to get Annual Interest Rate (I/Y)"),
            ],
        )
        show_summary(
            f"You borrow <b>{fmt_currency(rate_pv)}</b> and pay "
            f"<b>{fmt_currency(rate_pmt)}</b> per period for <b>{rate_n:,}</b> periods "
            f"({safe_div(rate_n, rate_ppy_eff):.1f} years), ending with <b>{fmt_currency(rate_fv)}</b> remaining. "
            f"That implies an Annual Interest Rate (I/Y) of <b>{fmt_pct(rate_annual)}</b> — "
            f"the true yearly cost of this loan. "
            f"On a car loan, this helps you compare dealer financing against bank offers."
        )
    else:
        st.error(
            "Could not solve for Interest Rate (I/Y) with these inputs. "
            "Try adjusting Present Value (PV), Periodic Payment (PMT), or Number of Periods (N)."
        )

# ── Time to Goal (N) ────────────────────────────────────────────────────────
with tab_n:
    st.markdown("### Time to Goal (N) Calculator")
    st.markdown("Find how many periods until you reach your financial target.")

    c1, c2, c3 = st.columns(3)
    with c1:
        n_pv = flex_input(
            "Present Value (PV) — Starting Amount ($)",
            default=10000.0,
            help=(
                "What you have today. "
                "Example: $10,000 already in your savings account."
            ),
            key="n_pv",
        )
        n_direction = show_pmt_direction_toggle("n_pmt_dir")
        n_pmt = flex_input(
            "Periodic Payment (PMT) — Amount per Period ($)",
            default=400.0,
            help=(
                "Dollar amount per period — direction set by the toggle above. "
                "Example: $400 deposited or withdrawn each month."
            ),
            key="n_pmt",
        )
        show_pmt_note(n_direction)
    with c2:
        n_fv = flex_input(
            "Future Value (FV) — Goal Amount ($)",
            default=50000.0,
            help=(
                "Your target balance. "
                "Example: $50,000 emergency fund goal."
            ),
            key="n_fv",
        )
        n_rate = flex_input(
            "Annual Interest Rate (I/Y) (%)",
            default=5.0,
            help=(
                "Expected annual return. "
                "Example: 5% in a high-yield savings account."
            ),
            key="n_rate",
        )
    with c3:
        n_ppy = flex_input(
            "Compounding Periods per Year",
            default=12,
            help=(
                "How often interest compounds. "
                "12 = monthly. Defaults to 12 if left blank."
            ),
            key="n_ppy",
            as_int=True,
            int_fallback=PPY_DEFAULT,
        )

    n_ppy_eff = effective_ppy(int(n_ppy))
    n_r = periodic_rate(n_rate, n_ppy_eff)
    n_pmt_s = pmt_signed(n_pmt, n_direction)
    n_pmt_contrib = cash_out(n_pmt)
    n_pmt_withdraw = cash_in(n_pmt)
    try:
        n_result = npf.nper(n_r, n_pmt_s, cash_out(n_pv), cash_in(n_fv))
        n_valid = np.isfinite(n_result) and n_result > 0
        n_result_contrib = npf.nper(n_r, n_pmt_contrib, cash_out(n_pv), cash_in(n_fv))
        n_result_withdraw = npf.nper(n_r, n_pmt_withdraw, cash_out(n_pv), cash_in(n_fv))
    except Exception:
        n_valid = False
        n_result = 0
        n_result_contrib = 0
        n_result_withdraw = 0

    st.markdown("---")
    if n_valid:
        n_periods = int(np.ceil(n_result))
        n_years = safe_div(n_periods, n_ppy_eff)
        n_mode_label = "adding" if is_contribution(n_direction) else "withdrawing"
        show_result(
            f"{n_periods:,} periods ({n_years:.1f} years)",
            f"Time to Goal (N) — periods until you reach {fmt_currency(n_fv)} "
            f"at {n_rate}% Annual Interest Rate (I/Y) while {n_mode_label} "
            f"{fmt_currency(n_pmt)} per period.",
        )
        c_val, _ = fmt_nper_periods(n_result_contrib, n_ppy_eff)
        w_val, w_cap = fmt_nper_periods(n_result_withdraw, n_ppy_eff)
        show_dual_scenarios(
            c_val,
            f"Periods needed if you add {fmt_currency(n_pmt)} each period.",
            w_val,
            w_cap if n_result_withdraw <= 0 else f"Periods if you withdraw {fmt_currency(n_pmt)} each period.",
        )
        st.plotly_chart(
            nper_progress_chart(n_pv, n_pmt_s, n_fv, n_rate, n_periods, n_ppy_eff),
            use_container_width=True,
        )
        rate_str = f"{n_rate}%/{n_ppy_eff}"
        n_pmt_excel = n_pmt_contrib if is_contribution(n_direction) else n_pmt_withdraw
        show_excel(
            f"=NPER({rate_str}, {n_pmt_excel:,.0f}, -{abs(n_pv):,.0f}, {abs(n_fv):,.0f})",
            [
                (f"{rate_str}", "Periodic interest rate — Annual Interest Rate (I/Y) divided by periods per year"),
                (
                    f"{n_pmt_excel:,.0f}",
                    "Periodic Payment (PMT) — negative when contributing, positive when withdrawing",
                ),
                (f"-{abs(n_pv):,.0f}", "Present Value (PV) — negative (money already invested)"),
                (f"{abs(n_fv):,.0f}", "Future Value (FV) — your target goal amount"),
            ],
        )
        show_summary(
            f"Starting with <b>{fmt_currency(n_pv)}</b> and saving "
            f"<b>{fmt_currency(n_pmt)}</b> every period at <b>{n_rate}%</b> "
            f"Annual Interest Rate (I/Y), you need <b>{n_periods:,}</b> periods "
            f"(about <b>{n_years:.1f} years</b>) to reach your goal of "
            f"<b>{fmt_currency(n_fv)}</b>. "
            f"Compound interest does part of the heavy lifting so you don't have to save every dollar yourself."
        )
    else:
        st.error(
            "Could not reach the Future Value (FV) goal with these inputs. "
            "Try increasing Periodic Payment (PMT), Present Value (PV), or Interest Rate (I/Y)."
        )

# ── Present Value (PV) ──────────────────────────────────────────────────────
with tab_pv:
    st.markdown("### Present Value (PV) Calculator")
    st.markdown("Calculate what a future sum of money is worth in today's dollars.")

    c1, c2, c3 = st.columns(3)
    with c1:
        pv_fv = flex_input(
            "Future Value (FV) — Target Amount ($)",
            default=100000.0,
            help=(
                "The amount you need in the future. "
                "Example: $100,000 needed for a down payment in 10 years."
            ),
            key="pv_fv",
        )
        pv_direction = show_pmt_direction_toggle("pv_pmt_dir")
        pv_pmt = flex_input(
            "Periodic Payment (PMT) — Amount per Period ($)",
            default=0.0,
            help=(
                "Dollar amount per period — direction set by the toggle above. "
                "Set to $0 if you only need a lump sum today."
            ),
            key="pv_pmt",
        )
        show_pmt_note(pv_direction)
    with c2:
        pv_rate = flex_input(
            "Annual Interest Rate (I/Y) (%)",
            default=6.0,
            help=(
                "Expected annual return used to discount future value. "
                "Example: 6% expected portfolio return."
            ),
            key="pv_rate",
        )
        pv_ppy = flex_input(
            "Compounding Periods per Year",
            default=12,
            help=(
                "Compounding frequency. "
                "12 = monthly compounding. Defaults to 12 if left blank."
            ),
            key="pv_ppy",
            as_int=True,
            int_fallback=PPY_DEFAULT,
        )
    with c3:
        pv_n = flex_input(
            "Number of Periods (N)",
            default=120,
            help=(
                "Periods until you need the money. "
                "Example: 120 monthly periods = 10 years."
            ),
            key="pv_n",
            as_int=True,
        )

    pv_ppy_eff = effective_ppy(int(pv_ppy))
    pv_r = periodic_rate(pv_rate, pv_ppy_eff)
    pv_pmt_s = pmt_signed(pv_pmt, pv_direction)
    pv_pmt_contrib = cash_out(pv_pmt)
    pv_pmt_withdraw = cash_in(pv_pmt)
    pv_result = npf.pv(pv_r, pv_n, pv_pmt_s, cash_out(pv_fv))
    pv_result_contrib = npf.pv(pv_r, pv_n, pv_pmt_contrib, cash_out(pv_fv))
    pv_result_withdraw = npf.pv(pv_r, pv_n, pv_pmt_withdraw, cash_out(pv_fv))
    pv_years = safe_div(pv_n, pv_ppy_eff)
    pv_mode_label = "contributing" if is_contribution(pv_direction) else "withdrawing"

    st.markdown("---")
    show_result(
        fmt_currency(pv_result),
        f"Present Value (PV) — invest this today to reach {fmt_currency(pv_fv)} "
        f"in {pv_years:.1f} years at {pv_rate}% Annual Interest Rate (I/Y) "
        f"while {pv_mode_label} {fmt_currency(pv_pmt)} per period.",
    )
    show_dual_scenarios(
        fmt_signed_currency(pv_result_contrib),
        f"Lump sum needed today if you add {fmt_currency(pv_pmt)} each period.",
        fmt_signed_currency(pv_result_withdraw),
        f"Lump sum needed today if you withdraw {fmt_currency(pv_pmt)} each period.",
    )
    st.plotly_chart(
        balance_progress_chart(
            pv_result, pv_pmt_s, pv_rate, pv_n, pv_ppy_eff, "Account Growth from Present Value (PV)"
        ),
        use_container_width=True,
    )
    rate_str = f"{pv_rate}%/{pv_ppy_eff}"
    pv_pmt_excel = pv_pmt_contrib if is_contribution(pv_direction) else pv_pmt_withdraw
    show_excel(
        f"=PV({rate_str}, {pv_n}, {pv_pmt_excel:,.0f}, -{abs(pv_fv):,.0f})",
        [
            (f"{rate_str}", "Periodic interest rate — Annual Interest Rate (I/Y) divided by compounding periods"),
            (f"{pv_n}", "Number of Periods (N) — time until you need the money"),
            (
                f"{pv_pmt_excel:,.0f}",
                "Periodic Payment (PMT) — negative when contributing, positive when withdrawing",
            ),
            (f"-{abs(pv_fv):,.0f}", "Future Value (FV) — negative (the future amount you need)"),
        ],
    )
    show_summary(
        f"To have <b>{fmt_currency(pv_fv)}</b> in <b>{pv_years:.0f} years</b> "
        f"({pv_n:,} periods) at <b>{pv_rate}%</b> Annual Interest Rate (I/Y)"
        + (
            f" while {'contributing' if is_contribution(pv_direction) else 'withdrawing'} "
            f"<b>{fmt_currency(pv_pmt)}</b> per period,"
            if pv_pmt > 0
            else ","
        )
        + f" you need to invest <b>{fmt_currency(pv_result)}</b> today. "
        f"Compare both modes above to see how adding vs withdrawing "
        f"{fmt_currency(pv_pmt)} per period changes the required Present Value (PV)."
    )
