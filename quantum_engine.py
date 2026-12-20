"""Quantum circuit construction and AerSimulator execution for Quantum Coin Flip.

This module uses Qiskit and Qiskit AerSimulator to place a single qubit into
an equal quantum superposition via a Hadamard (H) gate and measure it to
produce random classical bits (0 and 1).

Note: AerSimulator is a classical software simulator of quantum circuits and
does not represent measurements from physical quantum hardware.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Tuple

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator

# Supported experiment shot counts offered in the application UI.
ALLOWED_SHOTS: Tuple[int, ...] = (100, 500, 1000, 5000)


class QuantumSimulationError(RuntimeError):
    """Raised when creating or simulating the quantum circuit fails."""


@dataclass(frozen=True)
class CoinFlipResult:
    """Structured results from a single Quantum Coin Flip experiment."""

    shots: int
    zeros: int
    ones: int
    zero_pct: float
    one_pct: float
    zero_prob: float
    one_prob: float
    bit_sequence: Tuple[str, ...]
    circuit: QuantumCircuit
    timestamp: str
    backend_name: str


def create_coin_flip_circuit(explicit_init: bool = True) -> QuantumCircuit:
    """Create a 1-qubit, 1-classical-bit quantum coin flip circuit.

    Steps:
        1. Allocate 1 qubit (starts in |0>) and 1 classical bit.
        2. Optionally attach an explicit |0> initialization instruction for clarity.
        3. Apply a Hadamard (H) gate to put the qubit into |+> = (|0> + |1>) / sqrt(2).
        4. Measure the qubit into the classical bit.

    Args:
        explicit_init: When True, explicitly adds an initialize(|0>) instruction
            on qubit 0 so the |0> preparation step is visible in diagrams.

    Returns:
        A Qiskit QuantumCircuit ready for transpilation and simulation.
    """
    try:
        qreg = QuantumRegister(1, name="q")
        creg = ClassicalRegister(1, name="c")
        circuit = QuantumCircuit(qreg, creg, name="Quantum Coin Flip")

        if explicit_init:
            # Explicitly prepare the |0> state so beginners see the initial state.
            circuit.initialize([1, 0], qreg[0])

        # Apply Hadamard gate to create an equal superposition of |0> and |1>.
        circuit.h(qreg[0])

        # Measure the qubit into the classical bit to collapse superposition to 0 or 1.
        circuit.measure(qreg[0], creg[0])
        return circuit
    except Exception as exc:
        raise QuantumSimulationError(
            f"Failed to construct the quantum coin flip circuit: {exc}"
        ) from exc


def run_quantum_coin_flip(shots: int) -> CoinFlipResult:
    """Execute the Quantum Coin Flip circuit on Qiskit's AerSimulator.

    Args:
        shots: Number of measurement repetitions. Must be one of ALLOWED_SHOTS
            (100, 500, 1000, 5000).

    Returns:
        CoinFlipResult containing counts, percentages, probabilities, raw bit
        sequence from simulator memory, circuit object, and metadata.

    Raises:
        ValueError: If shots is not an integer in ALLOWED_SHOTS.
        QuantumSimulationError: If simulation execution fails.
    """
    if isinstance(shots, bool) or not isinstance(shots, int) or shots not in ALLOWED_SHOTS:
        allowed_str = ", ".join(str(s) for s in ALLOWED_SHOTS)
        raise ValueError(
            f"Invalid number of shots ({shots!r}). Choose one of: {allowed_str}."
        )

    circuit = create_coin_flip_circuit(explicit_init=True)

    try:
        simulator = AerSimulator()
        compiled_circuit = transpile(circuit, simulator)
        job = simulator.run(compiled_circuit, shots=shots, memory=True)
        result = job.result()

        counts = result.get_counts(compiled_circuit)
        zeros = int(counts.get("0", 0))
        ones = int(counts.get("1", 0))

        if zeros + ones != shots:
            raise QuantumSimulationError(
                f"Unexpected measurement count total: expected {shots}, got {zeros + ones}."
            )

        # Retrieve the individual simulated bit outcomes ('0' or '1') per shot.
        raw_memory = tuple(result.get_memory(compiled_circuit))

        zero_prob = zeros / shots
        one_prob = ones / shots

        return CoinFlipResult(
            shots=shots,
            zeros=zeros,
            ones=ones,
            zero_pct=zero_prob * 100.0,
            one_pct=one_prob * 100.0,
            zero_prob=zero_prob,
            one_prob=one_prob,
            bit_sequence=raw_memory,
            circuit=circuit,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            backend_name=simulator.name,
        )
    except QuantumSimulationError:
        raise
    except Exception as exc:
        raise QuantumSimulationError(
            f"Quantum simulation failed on AerSimulator: {exc}"
        ) from exc
