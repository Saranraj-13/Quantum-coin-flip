"""Streamlit web application for Quantum Coin Flip (Quantum Random Number Generator).

Uses Qiskit and Qiskit AerSimulator to generate random binary outcomes (0 and 1)
via single-qubit superposition (Hadamard gate) and measurement.

Note: AerSimulator is a software simulator and does not represent measurements
from physical quantum hardware.
"""

from __future__ import annotations

from typing import Any, Dict, List

import matplotlib.pyplot as plt
import streamlit as st

from quantum_engine import (
    ALLOWED_SHOTS,
    CoinFlipResult,
    QuantumSimulationError,
    create_coin_flip_circuit,
    run_quantum_coin_flip,
)
from visualization import (
    create_circuit_figure,
    create_history_trend_chart,
    create_probability_bar_chart,
)

# Page configuration must be the first Streamlit command.
st.set_page_config(
    page_title="Quantum Coin Flip | QRNG",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_theme() -> None:
    """Apply a responsive dark navy and purple quantum computing UI theme."""
    st.markdown(
        """
        <style>
        /* Root app background: deep dark navy with subtle radial purple glow */
        .stApp {
            background: radial-gradient(circle at 15% 10%, #1B1445 0%, #0A0F24 45%, #060916 100%);
            color: #F1F5F9;
        }

        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0D132B 0%, #11183A 100%);
            border-right: 1px solid rgba(139, 92, 246, 0.28);
        }
        [data-testid="stSidebar"] * {
            color: #E2E8F0;
        }

        /* Top hero banner */
        .quantum-hero {
            background: linear-gradient(135deg, rgba(30, 27, 75, 0.92), rgba(15, 23, 54, 0.95));
            border: 1px solid rgba(168, 85, 247, 0.42);
            border-radius: 16px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.15rem;
            box-shadow: 0 10px 30px rgba(10, 10, 35, 0.55);
        }
        .quantum-hero h1 {
            margin: 0 0 0.45rem 0;
            font-size: clamp(1.65rem, 3vw, 2.35rem);
            font-weight: 800;
            background: linear-gradient(90deg, #E2E8F0, #C084FC, #38BDF8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .quantum-hero p {
            margin: 0;
            color: #CBD5E1;
            font-size: 1rem;
            line-height: 1.55;
        }

        /* Simulator disclaimer banner */
        .simulator-notice {
            background: rgba(56, 189, 248, 0.10);
            border-left: 4px solid #38BDF8;
            border-top: 1px solid rgba(56, 189, 248, 0.25);
            border-right: 1px solid rgba(56, 189, 248, 0.25);
            border-bottom: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-bottom: 1.25rem;
            color: #E0F2FE;
            font-size: 0.92rem;
        }

        /* Glassmorphic section card */
        .q-card {
            background: rgba(17, 24, 54, 0.86);
            border: 1px solid rgba(139, 92, 246, 0.30);
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 8px 22px rgba(5, 8, 24, 0.4);
        }
        .q-card h3 {
            margin-top: 0;
            color: #E9D5FF;
            font-size: 1.1rem;
        }

        /* Metric cards grid */
        .metric-card {
            background: linear-gradient(160deg, rgba(25, 33, 72, 0.95), rgba(15, 20, 46, 0.95));
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 12px;
            padding: 0.95rem 1rem;
            text-align: center;
            margin-bottom: 0.75rem;
        }
        .metric-label {
            color: #94A3B8;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.3rem;
        }
        .metric-value {
            color: #F8FAFC;
            font-size: clamp(1.35rem, 2.2vw, 1.75rem);
            font-weight: 700;
        }
        .metric-sub {
            color: #C084FC;
            font-size: 0.84rem;
            margin-top: 0.2rem;
        }

        /* Generated bit pills */
        .bit-stream-box {
            background: #090E21;
            border: 1px solid rgba(139, 92, 246, 0.28);
            border-radius: 10px;
            padding: 0.85rem 1rem;
            font-family: "Courier New", Consolas, monospace;
            font-size: 0.95rem;
            line-height: 1.7;
            word-break: break-word;
            color: #E2E8F0;
        }
        .bit-0 {
            color: #38BDF8;
            font-weight: 700;
        }
        .bit-1 {
            color: #C084FC;
            font-weight: 700;
        }

        /* Primary action button styling */
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #7C3AED 0%, #9333EA 55%, #6366F1 100%);
            color: #FFFFFF;
            border: 1px solid rgba(192, 132, 252, 0.55);
            border-radius: 10px;
            font-weight: 700;
            padding: 0.55rem 1.25rem;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(139, 92, 246, 0.45);
        }

        /* Secondary button styling */
        .stButton > button {
            border-radius: 10px;
            border: 1px solid rgba(139, 92, 246, 0.35);
            background-color: #161E42;
            color: #F1F5F9;
        }

        /* Responsive tweaks for smaller screens */
        @media (max-width: 768px) {
            .quantum-hero {
                padding: 1.1rem 1.15rem;
            }
            .q-card {
                padding: 0.95rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize Streamlit session_state keys safely."""
    if "experiment_history" not in st.session_state:
        st.session_state.experiment_history = []
    if "latest_result" not in st.session_state:
        st.session_state.latest_result = None
    if "selected_shots" not in st.session_state:
        st.session_state.selected_shots = 1000


def execute_and_record_experiment(shots: int) -> None:
    """Run a quantum coin flip simulation and store it in session history."""
    try:
        result: CoinFlipResult = run_quantum_coin_flip(shots)
        st.session_state.latest_result = result
        run_id = len(st.session_state.experiment_history) + 1
        st.session_state.experiment_history.append(
            {
                "run_id": run_id,
                "timestamp": result.timestamp,
                "shots": result.shots,
                "zeros": result.zeros,
                "ones": result.ones,
                "zero_pct": round(result.zero_pct, 2),
                "one_pct": round(result.one_pct, 2),
                "backend": result.backend_name,
            }
        )
    except (ValueError, QuantumSimulationError) as exc:
        st.error(f"Simulation Error: {exc}")
    except Exception as exc:
        st.error(f"An unexpected error occurred during simulation: {exc}")


def render_hero_and_disclaimer() -> None:
    """Render the main Quantum Coin Flip title, explanation, and simulator note."""
    st.markdown(
        """
        <div class="quantum-hero">
            <h1>⚛️ Quantum Coin Flip</h1>
            <p>
                A Quantum Random Number Generator (QRNG) powered by <strong>Qiskit</strong>.
                Unlike classical pseudo-random algorithms that follow deterministic math formulas,
                quantum randomness arises from placing a qubit into an equal superposition using a
                <strong>Hadamard (H) gate</strong> and measuring it—collapsing the quantum state
                to <strong>0</strong> or <strong>1</strong> with an ideal 50% / 50% probability.
            </p>
        </div>
        <div class="simulator-notice">
            <strong>Simulator Notice:</strong> All experiments in this app run on Qiskit's
            <code>AerSimulator</code>, a classical software simulator of quantum circuits.
            It demonstrates quantum circuit mechanics and statistical sampling, and
            <strong>does not represent measurements from physical quantum hardware</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str, subtext: str = "") -> None:
    """Render a styled metric card using dark navy & purple HTML."""
    sub_html = f'<div class="metric-sub">{subtext}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_circuit_section() -> None:
    """Display the 1-qubit quantum circuit diagram and gate breakdown."""
    st.markdown(
        """
        <div class="q-card">
            <h3>1. Quantum Circuit (1 Qubit, 1 Classical Bit)</h3>
            <p style="color:#CBD5E1; margin-bottom:0.25rem;">
                Qubit <code>q₀</code> is initialized in state <code>|0⟩</code>, passed through a
                <strong>Hadamard (H)</strong> gate to enter superposition
                <code>(|0⟩ + |1⟩) / √2</code>, and measured into classical bit <code>c₀</code>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        circuit = (
            st.session_state.latest_result.circuit
            if st.session_state.latest_result is not None
            else create_coin_flip_circuit(explicit_init=True)
        )
        fig = create_circuit_figure(circuit)
        st.pyplot(fig, width="stretch")
        plt.close(fig)
    except Exception as exc:
        st.error(f"Could not render the quantum circuit diagram: {exc}")


def render_result_analysis(result: CoinFlipResult) -> None:
    """Render counts, percentages, probability bar chart, and bit preview."""
    st.markdown("### 2. Result Analysis")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        render_metric_card("Total Measurements", f"{result.shots:,}", "Shots executed")
    with col2:
        render_metric_card("Zeros (0)", f"{result.zeros:,}", "Heads outcome")
    with col3:
        render_metric_card("Ones (1)", f"{result.ones:,}", "Tails outcome")
    with col4:
        render_metric_card("Zero Percentage", f"{result.zero_pct:.2f}%", "Target: 50.00%")
    with col5:
        render_metric_card("One Percentage", f"{result.one_pct:.2f}%", "Target: 50.00%")

    st.markdown("### 3. Probability Distribution")
    try:
        chart_fig = create_probability_bar_chart(result.zeros, result.ones, result.shots)
        st.pyplot(chart_fig, width="stretch")
        plt.close(chart_fig)
    except Exception as exc:
        st.error(f"Could not generate probability chart: {exc}")

    # Show generated random bit stream from AerSimulator memory.
    st.markdown("### 4. Generated Quantum Random Bits")
    preview_limit = min(120, len(result.bit_sequence))
    preview_bits = result.bit_sequence[:preview_limit]
    colored_bits = " ".join(
        f'<span class="bit-0">0</span>' if bit == "0" else f'<span class="bit-1">1</span>'
        for bit in preview_bits
    )
    st.markdown(
        f"""
        <div class="q-card">
            <p style="color:#CBD5E1; margin-bottom:0.6rem;">
                Showing the first <strong>{preview_limit}</strong> of
                <strong>{result.shots:,}</strong> simulated measurement outcomes from
                <code>AerSimulator</code>:
            </p>
            <div class="bit-stream-box">{colored_bits}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("View / Download Full Generated Bit Sequence"):
        full_bitstring = "".join(result.bit_sequence)
        st.text_area(
            "Complete binary output (0s and 1s)",
            value=full_bitstring,
            height=120,
            disabled=True,
        )
        st.download_button(
            label="Download Random Bits (.txt)",
            data=full_bitstring,
            file_name=f"quantum_coin_flip_{result.shots}_bits.txt",
            mime="text/plain",
        )


def render_history_section(compact: bool = False) -> None:
    """Display session experiment history table and trend visualization."""
    history: List[Dict[str, Any]] = st.session_state.experiment_history

    st.markdown("### Experiment Session History")
    if not history:
        st.info(
            "No experiments recorded in this session yet. Select a shot count and click "
            "**Flip Quantum Coin** to run your first simulation."
        )
        return

    display_rows = [
        {
            "Run #": item["run_id"],
            "Timestamp": item["timestamp"],
            "Shots": item["shots"],
            "Zeros (0)": item["zeros"],
            "Ones (1)": item["ones"],
            "Zeros (%)": f"{item['zero_pct']:.2f}%",
            "Ones (%)": f"{item['one_pct']:.2f}%",
            "Backend": item["backend"],
        }
        for item in reversed(history)
    ]

    st.dataframe(display_rows, width="stretch", hide_index=True)

    if not compact and len(history) >= 2:
        try:
            trend_fig = create_history_trend_chart(history)
            st.pyplot(trend_fig, width="stretch")
            plt.close(trend_fig)
        except Exception as exc:
            st.error(f"Could not render history trend chart: {exc}")

    if st.button("Clear Session History", key=f"clear_hist_{compact}"):
        st.session_state.experiment_history = []
        st.session_state.latest_result = None
        st.rerun()


def render_how_it_works_page() -> None:
    """Render beginner-friendly educational guide on quantum coin flips."""
    st.markdown(
        """
        <div class="q-card">
            <h3>How Quantum Coin Flip Works</h3>
            <p style="color:#CBD5E1; line-height:1.65;">
                A classical computer uses deterministic math formulas (pseudo-random number generators)
                that can repeat or be predicted if the initial seed is known. In contrast, a quantum
                coin flip relies on quantum mechanics:
            </p>
            <ol style="color:#E2E8F0; line-height:1.75;">
                <li><strong>Initialize in |0⟩:</strong> We start with one qubit in the ground state <code>|0⟩</code> and one classical bit <code>c</code>.</li>
                <li><strong>Apply Hadamard (H) Gate:</strong> The H gate transforms <code>|0⟩</code> into an equal superposition:
                    <code>|+⟩ = (|0⟩ + |1⟩) / √2</code>. Before measurement, the qubit has a 50% probability amplitude squared for 0 and 50% for 1.</li>
                <li><strong>Measure:</strong> Measuring the qubit collapses the superposition to a definite classical outcome—either <code>0</code> or <code>1</code>—and stores it in the classical bit.</li>
                <li><strong>Repeat for N Shots:</strong> Repeating the circuit 100, 500, 1000, or 5000 times shows the Law of Large Numbers: larger shot counts typically hover closer to 50% / 50%.</li>
            </ol>
        </div>
        <div class="q-card">
            <h3>Simulator vs. Physical Quantum Hardware</h3>
            <p style="color:#CBD5E1; line-height:1.65;">
                This application executes circuits using <code>qiskit_aer.AerSimulator</code>.
                <strong>AerSimulator is a classical software simulator</strong> running on your CPU;
                it simulates quantum state probabilities mathematically and samples outcomes in software.
                It does <strong>not</strong> connect to or represent measurements from physical quantum
                hardware (which also exhibits real-world gate noise, decoherence, and readout errors).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Application entry point."""
    inject_custom_theme()
    init_session_state()

    with st.sidebar:
        st.markdown("## ⚛️ Navigation")
        page = st.radio(
            "Select View",
            options=(
                "Home Dashboard",
                "Quantum Circuit",
                "Experiment History",
                "How It Works",
            ),
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("### Experiment Settings")
        shots = st.select_slider(
            "Number of Experiments (Shots)",
            options=list(ALLOWED_SHOTS),
            value=st.session_state.selected_shots,
            help="Choose how many times to prepare, superpose, and measure the qubit.",
        )
        st.session_state.selected_shots = shots

        if st.button("🎲 Flip Quantum Coin", type="primary", width="stretch"):
            execute_and_record_experiment(shots)

        st.divider()
        st.caption(
            f"Session runs completed: **{len(st.session_state.experiment_history)}**\n\n"
            "Backend: `AerSimulator` (Software Simulator)"
        )

    render_hero_and_disclaimer()

    if page == "Home Dashboard":
        # Quick inline control bar so mobile and desktop users can run directly on the dashboard.
        ctrl_col1, ctrl_col2 = st.columns([3, 1])
        with ctrl_col1:
            inline_shots = st.segmented_control(
                "Select Number of Experiments (Shots)",
                options=list(ALLOWED_SHOTS),
                default=st.session_state.selected_shots,
                key="inline_shots_control",
            )
            if inline_shots is not None:
                st.session_state.selected_shots = inline_shots
        with ctrl_col2:
            st.markdown("<div style='height: 1.65rem;'></div>", unsafe_allow_html=True)
            if st.button(
                "🎲 Run Quantum Flip",
                type="primary",
                width="stretch",
                key="inline_run_btn",
            ):
                execute_and_record_experiment(st.session_state.selected_shots)

        # Run an initial default experiment automatically on first load so the dashboard is live.
        if st.session_state.latest_result is None and not st.session_state.experiment_history:
            execute_and_record_experiment(st.session_state.selected_shots)

        render_circuit_section()

        if st.session_state.latest_result is not None:
            render_result_analysis(st.session_state.latest_result)

        st.divider()
        render_history_section(compact=True)

    elif page == "Quantum Circuit":
        render_circuit_section()
        st.markdown(
            """
            <div class="q-card">
                <h3>Circuit Inspection Details</h3>
                <ul style="color:#CBD5E1; line-height:1.7;">
                    <li><strong>Qubits:</strong> 1 (<code>q₀</code>)</li>
                    <li><strong>Classical Bits:</strong> 1 (<code>c₀</code>)</li>
                    <li><strong>Initial State:</strong> <code>|0⟩</code></li>
                    <li><strong>Quantum Gate:</strong> Hadamard <code>H</code> on <code>q₀</code></li>
                    <li><strong>Measurement:</strong> <code>q₀ → c₀</code></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif page == "Experiment History":
        render_history_section(compact=False)

    elif page == "How It Works":
        render_how_it_works_page()


if __name__ == "__main__":
    main()
