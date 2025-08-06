import tkinter as tk
from tkinter import messagebox

class Process:
    def __init__(self, size, start_time, burst_time):
        self.size = size  
        self.start_time = start_time 
        self.burst_time = burst_time  
        self.finished_time = None  
        self.partition = None  

class Partition:
    def __init__(self, size):
        self.size = size  
        self.is_free = True 
        self.process = None  
        self.queue = [] 
        self.time = 0 

def first_fit(partitions, process):
    for i, par in enumerate(partitions):
        if par.is_free and par.size >= process.size:
            return i
    return -1

def best_fit(partitions, process):
    best_index = -1
    min_diff = float('inf')
    for i, par in enumerate(partitions):
        if par.is_free and par.size >= process.size:
            diff = par.size - process.size
            if diff < min_diff:
                min_diff = diff
                best_index = i
    return best_index

def worst_fit(partitions, process):
    worst_index = -1
    max_diff = -1
    for i, par in enumerate(partitions):
        if par.is_free and par.size >= process.size:
            diff = par.size - process.size
            if diff > max_diff:
                max_diff = diff
                worst_index = i
    return worst_index

def next_fit(partitions, process, last_allocated):
    n = len(partitions)
    start = (last_allocated[0] + 1) % n
    for i in range(n):
        index = (start + i) % n
        par = partitions[index]
        if par.is_free and par.size >= process.size:
            last_allocated[0] = index
            return index
    return -1

def sorted_process_list(sizes, start_times, burst_times):
    processes = []
    for i in range(len(sizes)):
        p = Process(sizes[i], start_times[i], burst_times[i])
        processes.append(p)
    processes.sort(key=lambda p: p.start_time)
    return processes

def find_index(algorithm, lastindx, proc, parts):
    if algorithm == "First Fit":
        index = first_fit(parts, proc)
    elif algorithm == "Best Fit":
        index = best_fit(parts, proc)
    elif algorithm == "Worst Fit":
        index = worst_fit(parts, proc)
    elif algorithm == "Next Fit":
        index = next_fit(parts, proc, lastindx)
    return index

def single_queue(mem_s, parts, processes, alg):
    time = 0
    queue = processes[:]
    in_mem = []
    finished = []
    last_allocated = [-1]

    while queue or in_mem:
        for proc in queue[:]:
            if proc.start_time <= time:
                indx = find_index(alg, last_allocated, proc, parts)
                if indx != -1:
                    part = parts[indx]
                    part.is_free = False
                    part.process = proc
                    proc.partition = part
                    in_mem.append(proc)
                    queue.remove(proc)

        for proc in in_mem[:]:
            if proc.start_time + proc.burst_time == time:
                proc.finished_time = time
                proc.partition.is_free = True
                proc.partition.process = None
                finished.append(proc)
                in_mem.remove(proc)

        time += 1
        root.update()
    
    total_time = time
    used = sum((p.partition.size * p.burst_time) for p in finished)
    utilization = (used / (mem_s * total_time)) * 100 if total_time > 0 else 0

    return total_time, utilization

def multi_queues(mem_s, parts, processes, alg):
    last_allocated = [-1]
    in_mem = []
    finished = []

    for part in parts:
        part.queue = []
        part.time = 0

    for p in processes:
        idx = find_index(alg, last_allocated, p, parts)
        if idx != -1:
            parts[idx].queue.append(p)

    for part in parts:
        part.queue.sort(key=lambda p: p.start_time)

    while any(part.queue or (part.process and part.process not in finished) for part in parts):
        for part in parts:
            if part.is_free and part.queue:
                proc = part.queue[0]
                if proc.start_time <= part.time:
                    part.is_free = False
                    part.process = proc
                    proc.partition = part
                    proc.start_time = max(proc.start_time, part.time)
                    proc.finish_time = proc.start_time + proc.burst_time
                    part.time = proc.finish_time
                    in_mem.append(proc)
                    part.queue.pop(0)

            if part.process and part.process.finish_time <= part.time:
                part.process.finished_time = part.time
                finished.append(part.process)
                in_mem.remove(part.process)
                part.is_free = True
                part.process = None
                
        for part in parts:
            if part.queue or part.process:
                part.time += 1

    total_time = max(part.time for part in parts) if parts else 0
    used = sum(p.partition.size * p.burst_time for p in finished)
    utilization = (used / (mem_s * total_time)) * 100 if total_time > 0 else 0

    return total_time, utilization



root = tk.Tk()
root.title("MEMORY MANAGEMENT")
root.geometry("800x600")
root.configure(bg="#7D97D0")
label = tk.Label(root, text="ENTER THE REQUESTED INFORMATION",
                 bg="#7D97D0", fg="#472C5B",
                 font=("Segoe UI", 16, "bold"))
label.pack(pady=25)
input_frame = tk.Frame(root, bg="#7D97D0")
input_frame.pack(pady=0)

tk.Label(input_frame, text="memory size:", fg="white", bg="#7D97D0").grid(row=0, column=0)
mem_size = tk.Entry(input_frame)
mem_size.grid(row=0, column=1)

tk.Label(input_frame, text="number of process:", fg="white", bg="#7D97D0").grid(row=1, column=0)
num_proc = tk.Entry(input_frame)
num_proc.grid(row=1, column=1)

tk.Label(input_frame, text="partitions:", fg="white", bg="#7D97D0").grid(row=2, column=0)
partitions = tk.Entry(input_frame)
partitions.grid(row=2, column=1)

tk.Label(input_frame, text="Allocation Algorithm:", fg="white", bg="#7D97D0").grid(row=3, column=0)
algorithm_var = tk.StringVar(value="First Fit")
algorithm_menu = tk.OptionMenu(input_frame, algorithm_var, "First Fit", "Best Fit", "Worst Fit", "Next Fit")
algorithm_menu.grid(row=3, column=1)

def create_matrix_inputs():
    try:
        ms = int(mem_size.get())
        npr = int(num_proc.get())
        parts = [int(x) for x in partitions.get().split()]
        if not parts:
            raise ValueError("Partitions list cannot be empty")
    except ValueError:
        messagebox.showerror("Error", "Enter valid integers for memory size, number of processes, and partitions.")
        return

    for widget in root.pack_slaves():
        if isinstance(widget, tk.Frame) and widget not in [input_frame]:
            widget.destroy()

    input_frame1 = tk.Frame(root, bg="#7D97D0")
    input_frame1.pack(pady=0)

    tk.Label(input_frame1, text="processes size:", fg="white", bg="#7D97D0").grid(row=0, column=0)
    proc_size = tk.Entry(input_frame1)
    proc_size.grid(row=0, column=1)

    tk.Label(input_frame1, text="processes start times:", fg="white", bg="#7D97D0").grid(row=1, column=0)
    proc_start = tk.Entry(input_frame1)
    proc_start.grid(row=1, column=1)

    tk.Label(input_frame1, text="processes burst times:", fg="white", bg="#7D97D0").grid(row=2, column=0)
    proc_time = tk.Entry(input_frame1)
    proc_time.grid(row=2, column=1)

    def inputsToArray():
        try:
            expected_count = int(num_proc.get())
            sizes = [int(x) for x in proc_size.get().split()]
            starts = [int(x) for x in proc_start.get().split()]
            bursts = [int(x) for x in proc_time.get().split()]

            if not (len(sizes) == len(starts) == len(bursts) == expected_count):
                messagebox.showerror("Error", f"The number of entries in each field must be exactly {expected_count}.")
                return

            selected_algorithm = algorithm_var.get()
            processes_inorder = sorted_process_list(sizes, starts, bursts)
            Partitions = [Partition(size) for size in parts]
            t1, u1 = single_queue(ms, Partitions, processes_inorder, selected_algorithm)
            Partitions2 = [Partition(size) for size in parts]
            t2, u2 = multi_queues(ms, Partitions2, processes_inorder, selected_algorithm)

            messagebox.showinfo("Results", f"Single Queue - Total Time: {t1}, Memory Utilization: {u1:.2f}%\n"
                                         f"Multiple Queue - Total Time: {t2}, Memory Utilization: {u2:.2f}%")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")

    tk.Button(input_frame1, text="submit", bg="#472C5B", fg="white", command=inputsToArray).grid(row=3, columnspan=3, pady=15)

tk.Button(input_frame, text="continue", bg="#472C5B", fg="white", command=create_matrix_inputs).grid(row=4, columnspan=3, pady=15)

root.mainloop()
