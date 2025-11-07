
# 📘 RHS Scheduler Simulation

### Author: Tri Lam  
### PSID: 1916079  
### Course: Real-Time Systems and Embedded Programming  
### Project Title: *Simulating Rate-Harmonized Scheduling (RHS) in Real-Time Embedded Systems*

---

## 🔧 Requirements

Before running the simulation, make sure the following Python packages are installed:

```bash
pip install matplotlib pandas
```

---

## ▶️ How to Run

1. Place `rhs.py` in your working directory.

2. Run the simulation with:

```bash
python rhs.py
```

---

## 📂 Output Files Generated

Running the script will create:

- **Gantt chart images** for each scheduler and task set  
  e.g.,  
  - `gantt_styled_RM_Random_U75.png`  
  - `gantt_styled_RHS_RTSS08_U17.png`

- **Timeline text files**  
  e.g., `timeline_EDF_RTSS08_U17.txt`

- **LaTeX snippets** for report integration:
  - `task_input_table.tex` — Input tables for both task sets
  - `summary_table.tex` — Comparison of missed deadlines & context switches
  - `gantt_figures.tex` — Gantt chart figure blocks for LaTeX

---

## 📊 What the Simulation Does

- Implements 3 scheduling algorithms: **Rate Monotonic (RM)**, **Earliest Deadline First (EDF)**, and **Rate-Harmonized Scheduling (RHS)**
- Simulates execution of:
  - 1 randomly generated task set
  - 1 task set taken from the RTSS 2008 paper
- Tracks:
  - Missed deadlines
  - Context switches
  - Timeline of task execution
- Outputs visuals and data to use in your LaTeX report or presentation

---

## 📄 Reference

This project is based on the paper:

> A. Rowe, K. Lakshmanan, H. Zhu, and R. Rajkumar,  
> “Rate-Harmonized Scheduling for Saving Energy,”  
> *Proc. of the 29th IEEE Real-Time Systems Symposium (RTSS),* 2008.
