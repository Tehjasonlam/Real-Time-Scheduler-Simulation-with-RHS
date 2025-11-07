import matplotlib.pyplot as plt
from collections import deque
import pandas as pd
import random

random.seed(42)  # For consistent random task set

# Task class
class Task:
    def __init__(self, name, period, execution_time):
        self.name = name
        self.period = period
        self.execution_time = execution_time
        self.deadline = period
        self.next_release = 0
        self.instances = deque()

    def release(self, current_time, base_rate=None, rhs=False):
        release_time = current_time
        if rhs and base_rate:
            if current_time % base_rate != 0:
                release_time = ((current_time // base_rate) + 1) * base_rate
        self.instances.append({
            "release_time": release_time,
            "deadline": release_time + self.deadline,
            "remaining_time": self.execution_time
        })
        self.next_release += self.period

# Random task set generator
def generate_random_task_set(n_tasks=3, min_period=4, max_period=20, min_util=0.05, max_util=0.5):
    task_set = []
    total_util = 0.0
    for i in range(n_tasks):
        period = random.randint(min_period, max_period)
        util = random.uniform(min_util, max_util)
        execution_time = max(1, int(util * period))
        task_set.append((f"T{i+1}", period, execution_time))
        total_util += execution_time / period
    return task_set, round(total_util, 2)

# Scheduler simulation
def simulate_scheduler(tasks_data, scheduler_type="RM", sim_time=50, base_rate=5):
    tasks = [Task(*data) for data in tasks_data]
    timeline = []
    missed_deadlines = 0
    context_switches = 0
    current_task_name = None

    for time in range(sim_time):
        for task in tasks:
            if time == task.next_release:
                task.release(time, base_rate, rhs=(scheduler_type == "RHS"))

        ready_instances = []
        for task in tasks:
            if task.instances and task.instances[0]["release_time"] <= time:
                ready_instances.append((task, task.instances[0]))

        if ready_instances:
            if scheduler_type == "RM":
                ready_instances.sort(key=lambda x: x[0].period)
            elif scheduler_type == "EDF":
                ready_instances.sort(key=lambda x: x[1]["deadline"])
            elif scheduler_type == "RHS":
                ready_instances.sort(key=lambda x: x[0].period)

            task, instance = ready_instances[0]
            instance["remaining_time"] -= 1

            if current_task_name != task.name:
                context_switches += 1
                current_task_name = task.name

            timeline.append((time, task.name))

            if instance["remaining_time"] == 0:
                task.instances.popleft()
        else:
            timeline.append((time, "IDLE"))
            current_task_name = None

        for task in tasks:
            while task.instances and task.instances[0]["deadline"] <= time and task.instances[0]["remaining_time"] > 0:
                missed_deadlines += 1
                task.instances.popleft()

    return timeline, missed_deadlines, context_switches

# Save timeline
def save_timeline_to_file(tag, timeline):
    with open(f"timeline_{tag}.txt", "w") as f:
        for time, task in timeline:
            f.write(f"{time}ms: {task}\n")

# Plot Gantt chart
def plot_styled_per_task_gantt(timeline, tag):
    task_colors = {"T1": "skyblue", "T2": "lightgreen", "T3": "salmon", "IDLE": "lightgrey"}
    task_rows = {"T1": 0, "T2": 1, "T3": 2}
    fig, ax = plt.subplots(figsize=(12, 2.5))
    for time, task in timeline:
        if task in task_rows:
            ax.barh(y=task_rows[task], width=1, left=time, height=0.6,
                    color=task_colors.get(task, "white"), edgecolor='black')
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["T1", "T2", "T3"])
    ax.set_title(f"Gantt Chart for {tag}", fontsize=14)
    ax.set_xlabel("Time (ms)")
    ax.set_xlim(0, 50)
    ax.set_ylim(-0.5, 2.5)
    ax.grid(True, axis='x', linestyle='--', linewidth=0.5)
    plt.tight_layout()
    plt.savefig(f"gantt_styled_{tag}.png")
    plt.close()

# ---- Run both task sets ----
summary_data = []

# Task Set 1: Random
random_task_set, random_util = generate_random_task_set()
tag_base_random = f"Random_U{int(random_util * 100)}"
print(f"\n🎲 Random Task Set (Util ≈ {random_util}): {random_task_set}")

for sched in ["RM", "EDF", "RHS"]:
    timeline, missed, switches = simulate_scheduler(random_task_set, scheduler_type=sched)
    tag = f"{sched}_{tag_base_random}"
    save_timeline_to_file(tag, timeline)
    plot_styled_per_task_gantt(timeline, tag)
    summary_data.append({
        "Set": "Random",
        "Utilization": random_util,
        "Scheduler": sched,
        "Missed Deadlines": missed,
        "Context Switches": switches
    })

# Task Set 2: RTSS 2008
rtss_task_set = [("T1", 10, 1), ("T2", 15, 1), ("T3", 26, 2)]
rtss_util = round(sum([e / p for _, p, e in rtss_task_set]), 2)
tag_base_rtss = f"RTSS08_U{int(rtss_util * 100)}"
print(f"\n📚 RTSS 2008 Task Set (Util ≈ {rtss_util}): {rtss_task_set}")

for sched in ["RM", "EDF", "RHS"]:
    timeline, missed, switches = simulate_scheduler(rtss_task_set, scheduler_type=sched)
    tag = f"{sched}_{tag_base_rtss}"
    save_timeline_to_file(tag, timeline)
    plot_styled_per_task_gantt(timeline, tag)
    summary_data.append({
        "Set": "RTSS08",
        "Utilization": rtss_util,
        "Scheduler": sched,
        "Missed Deadlines": missed,
        "Context Switches": switches
    })

# ----- LaTeX: Summary Table -----
df_summary = pd.DataFrame(summary_data)
df_pivot = df_summary.pivot(index=["Set", "Utilization"], columns="Scheduler", values=["Missed Deadlines", "Context Switches"])
df_pivot.columns = ['_'.join(col).strip() for col in df_pivot.columns.values]
df_pivot = df_pivot.reset_index()

with open("summary_table.tex", "w") as f:
    f.write("\\begin{table}[htbp]\n")
    f.write("\\caption{Summary of Simulation Results}\n")
    f.write("\\begin{center}\n")
    f.write("\\begin{tabular}{|c|c|c|c|c|c|c|c|}\n")
    f.write("\\hline\n")
    f.write("Set & Util & RM Miss & RM Sw & EDF Miss & EDF Sw & RHS Miss & RHS Sw \\\\\n")
    f.write("\\hline\n")
    for _, row in df_pivot.iterrows():
        f.write(f"{row['Set']} & {row['Utilization']:.2f} & {int(row['Missed Deadlines_RM'])} & "
                f"{int(row['Context Switches_RM'])} & {int(row['Missed Deadlines_EDF'])} & "
                f"{int(row['Context Switches_EDF'])} & {int(row['Missed Deadlines_RHS'])} & "
                f"{int(row['Context Switches_RHS'])} \\\\\n")
    f.write("\\hline\n")
    f.write("\\end{tabular}\n")
    f.write("\\label{tab:results}\n")
    f.write("\\end{center}\n")
    f.write("\\end{table}\n")

# ----- LaTeX: Gantt Charts -----
with open("gantt_figures.tex", "w") as f:
    for row in summary_data:
        sched = row["Scheduler"]
        setname = row["Set"]
        util_int = int(row["Utilization"] * 100)
        tag = f"{sched}_{setname}_U{util_int}"
        filename = f"gantt_styled_{tag}.png"
        f.write(
            f"\\begin{{figure}}[htbp]\n"
            f"\\centerline{{\\includegraphics[width=\\linewidth]{{{filename}}}}}\n"
            f"\\caption{{{sched} Scheduler Gantt Chart ({setname} Task Set, Utilization: {row['Utilization']:.2f})}}\n"
            f"\\label{{fig:{sched.lower()}_{setname.lower()}}}\n"
            f"\\end{{figure}}\n\n"
        )

# ----- LaTeX: Task Input Table -----
with open("task_input_table.tex", "w") as f:
    f.write("\\begin{table}[htbp]\n\\caption{Random Task Set Input}\n\\begin{center}\n")
    f.write("\\begin{tabular}{|c|c|c|}\\hline\nTask & Period (ms) & Execution Time (ms) \\\\\n\\hline\n")
    for name, period, exec_time in random_task_set:
        f.write(f"{name} & {period} & {exec_time} \\\\\n")
    f.write("\\hline\n\\end{tabular}\n\\end{center}\n\\end{table}\n\n")

    f.write("\\begin{table}[htbp]\n\\caption{RTSS 2008 Task Set Input}\n\\begin{center}\n")
    f.write("\\begin{tabular}{|c|c|c|}\\hline\nTask & Period (ms) & Execution Time (ms) \\\\\n\\hline\n")
    for name, period, exec_time in rtss_task_set:
        f.write(f"{name} & {period} & {exec_time} \\\\\n")
    f.write("\\hline\n\\end{tabular}\n\\end{center}\n\\end{table}\n")
