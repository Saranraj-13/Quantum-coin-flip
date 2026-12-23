# Quantum Coin Flip – Quantum Random Number Generator

A beginner-friendly **Quantum Random Number Generator (QRNG)** web application built with **Python**, **Streamlit**, **Qiskit**, **Qiskit Aer**, and **Matplotlib**.

It demonstrates how quantum superposition and measurement produce random binary outcomes (`0` and `1`) using a 1-qubit quantum circuit.

> **Important Note on Simulation:**  
> This application executes quantum circuits using Qiskit's `AerSimulator`, which is a **classical software simulator**. It demonstrates quantum circuit design and statistical sampling, and **does not represent measurements from physical quantum hardware**.

---

## Features

- **Home Dashboard**: Dark navy and purple quantum computing UI with an intuitive introduction to quantum randomness.
- **Quantum Circuit Visualization**: Builds and renders a 1-qubit, 1-classical-bit circuit initialized in `|0⟩`, followed by a **Hadamard (H)** gate and measurement.
- **Random Bit Generation**: Run experiments with **100**, **500**, **1000**, or **5000** shots on `AerSimulator` (without using Python's `random` or NumPy's `random` modules).
- **Result Analysis**: Displays total measurements, counts for `0` and `1`, and percentage splits, plus the generated bit sequence with `.txt` export.
- **Data Visualization**: Bar chart showing the probability distribution of `0` and `1` alongside a **50% reference line**.
- **Session History**: Tracks all experiments run during the current session with counts, percentages, and a multi-run trend chart.

---

## Project Structure

```text
Quantum_coin_flip/
├── app.py               # Streamlit web application, layout, navigation, and session state
├── quantum_engine.py    # Qiskit quantum circuit creation and AerSimulator execution
├── visualization.py     # Matplotlib charts for circuit diagrams, probabilities, and history
├── requirements.txt     # Python package dependencies
└── README.md            # Setup, installation, and execution instructions
```

---

## Installation & Setup

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Streamlit web app from the project root directory:

```bash
streamlit run app.py
```

Streamlit will print a local URL (typically `http://localhost:8501`) that opens in your web browser.

---

## How the Quantum Circuit Works

1. **Initialization (`|0⟩`)**: A single qubit `q₀` starts in the ground state `|0⟩` alongside one classical bit `c₀`.
2. **Hadamard Gate (`H`)**: Applying `H` transforms `|0⟩` into an equal superposition state:
   $$|+\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}$$
3. **Measurement**: Measuring `q₀` collapses the superposition into classical bit `0` or `1`, each with a theoretical probability of **50%**.
4. **Repeated Shots**: Running the circuit for `100`, `500`, `1000`, or `5000` shots collects independent simulated outcomes and visualizes how empirical frequencies approach 50%.


---

## Live Demo

Try the Quantum Coin Flip application here:

[Open Quantum Coin Flip Website](https://quantum-coin-flip-vnv6v2ikrqgnvzxnyzqf3u.streamlit.app/)
