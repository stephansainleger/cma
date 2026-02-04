# CMA Simulator

A desktop application for simulating and visualizing monetary unit circulation within a mutual credit network. Built to model how a local currency combined with a mutual credit mechanism behaves over time.

## Overview

CMA Simulator runs configurable scenarios where wallets exchange monetary units through three types of operations (loadings, transactions, reconversions), then tracks how the system's key ratios evolve. The goal is to observe whether the correction rate mechanism successfully brings the BCM/CF ratio back toward the target bonus rate **B**.

## Features

- **Configurable simulation** with adjustable wallet counts, bonus rate, correction rate cap, and sequence count
- **5 correction formulas** to compare different rebalancing strategies
- **Interactive charts** with zoom, pan, and save (Matplotlib)
- **Data table** with per-sequence breakdown of all indicators
- **CSV export** of complete simulation results
- **Light/Dark mode** following system preferences (GNOME, Cinnamon, macOS, Windows)
- **Progress tracking** with real-time sequence counter during simulation

## Installation

### Requirements

- Python 3.12+
- Tkinter (included with Python on most systems)
- Linux (Ubuntu/Mint), macOS, or Windows

### Setup

```bash
git clone <repository-url> cma
cd cma
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run

```bash
source venv/bin/activate
python main.py
```

## Concepts

### Wallets

The simulation uses 5 types of wallets in 2 categories:

#### User Wallets

| Type | Description | Balance constraint |
|------|-------------|-------------------|
| **Particular** | Individual person wallet | Cannot go negative |
| **Commissioned Structure** | Business with commission mechanism | Cannot go negative |
| **Non-Commissioned Structure** | Business without commission | Cannot go negative |

#### Technical Wallets (unique instances)

| Type | Abbreviation | Description | Balance constraint |
|------|--------------|-------------|-------------------|
| **Coffre-Fort** | CF | Vault wallet | Can go negative |
| **Balance Crédit Mutuel** | BCM | Mutual credit balance | Can go negative |

### Operations

#### Loading

Credits a user wallet with monetary units. Each loading consists of two sub-operations:

- **From CF**: `amount_cf = total / (1 + B)`
- **From BCM**: `amount_bcm = amount_cf * B`

Where **B** is the bonus rate.

#### Transaction

A simple transfer between two user wallets. The sender's balance cannot go negative.

#### Reconversion

A structure wallet returns monetary units to the technical wallets:

- **Commissioned structure**: splits between CF `(1-C) * amount` and BCM `C * amount`, where **C** is the correction rate
- **Non-commissioned structure**: returns the full amount to CF only

### The Ratio and Correction Mechanism

The core principle: the ratio **R = |BCM| / |CF|** should converge toward the bonus rate **B**.

Since every loading always applies the same bonus rate **B**, the correction happens during reconversions. The correction rate **C** is calculated to nudge **R** back toward **B**, capped at a maximum **M**.

### Correction Formulas

| Formula | Equation | Convergence | Stability |
|---------|----------|-------------|-----------|
| **Convergent** | `C = min(M, (R-B) / R)` | Medium | High |
| **Linear** | `C = min(M, R - B)` | Slow | Very High |
| **Proportional** | `C = min(M, K * (R-B))` | Fast | Medium |
| **Stepped** | `C = M*α` where α depends on R/B | Variable | High |
| **Logarithmic** | `C = min(M, M * ln(R/B) / ln(2))` | Slow | Very High |

The **Stepped** formula uses these thresholds:

| Condition | Correction |
|-----------|------------|
| R/B > 2.0 | C = M |
| R/B > 1.5 | C = M * 0.75 |
| R/B > 1.2 | C = M * 0.50 |
| R/B > 1.0 | C = M * 0.25 |

## Simulation

### Sequence Behavior

Each sequence randomly executes:

- **Loadings**: random subset of user wallets, each loaded with 10-200 units (max 1 per wallet)
- **Transactions**: random transfers between user wallets (max 1 sent per wallet, amount ≤ sender balance)
- **Reconversions**: random subset of structure wallets (max 1 per structure, amount ≤ structure balance)

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| Particular wallets | 300 | Number of individual wallets |
| Commissioned structures | 50 | Number of commissioned structure wallets |
| Non-commissioned structures | 50 | Number of non-commissioned structure wallets |
| Bonus rate B | 2% | Target ratio for BCM/CF |
| Max correction rate M | 2.5% | Cap on the correction rate C |
| Sequences | 1000 | Number of simulation rounds |
| Correction formula | Convergent | Algorithm for computing C |
| Factor K | 3.0 | Amplification factor (proportional formula only) |

### Tracked Indicators

Per sequence:

- CF balance
- BCM balance
- Ratio R = |BCM| / |CF|
- Loading count
- Transaction count
- Commissioned reconversion count (with individual and average C values)
- Non-commissioned reconversion count

## User Interface

### Configuration Screen

Form with all simulation parameters, formula selector with a **?** button showing formula details (equation, advantages, disadvantages). The K factor field appears only when the proportional formula is selected.

### Results Screen (3 tabs)

**Summary** — scenario variables, execution time, operation totals, final ratio R, and action buttons (restart, new simulation, CSV export).

**Graphs** — two interactive Matplotlib charts:
1. CF and BCM balance evolution over sequences
2. Ratio R vs. target B over sequences

The toolbar provides zoom, pan, and image export.

**Table** — scrollable table with all per-sequence data.

## Project Structure

```
cma/
├── main.py                         # Entry point
├── requirements.txt                # Dependencies
├── cma/
│   ├── __init__.py
│   ├── config.py                   # Configuration, enums, defaults
│   ├── models/
│   │   ├── wallet.py               # Wallet class hierarchy (6 types)
│   │   ├── operation.py            # Operation classes (loading, transaction, reconversion)
│   │   └── database.py             # SQLite storage for sequence data
│   ├── engine/
│   │   ├── calculations.py         # Ratio, correction rate, and amount calculations
│   │   ├── sequence.py             # Single sequence execution logic
│   │   └── simulator.py            # Orchestrator (init, run, collect results)
│   ├── ui/
│   │   ├── app.py                  # Main application (Tkinter)
│   │   ├── theme.py                # Light/dark mode detection
│   │   ├── components/
│   │   │   ├── form.py             # Configuration form with formula selector
│   │   │   ├── progress.py         # Progress modal
│   │   │   └── tabs.py             # Tab manager
│   │   └── views/
│   │       ├── summary.py          # Summary tab
│   │       ├── graph.py            # Charts tab (Matplotlib)
│   │       └── table.py            # Data table tab
│   └── export/
│       └── csv_export.py           # CSV export with metadata header
└── tests/
    └── __init__.py
```

## Dependencies

| Package | Purpose |
|---------|---------|
| `matplotlib` | Interactive charts with TkAgg backend |
| `darkdetect` | System theme detection (macOS/Windows fallback) |

Tkinter and SQLite are part of the Python standard library.

## License

AGPLv3 — see [LICENSE](LICENSE).
