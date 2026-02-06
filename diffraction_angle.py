import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import numpy as np
import json
import os

# Visualization Libraries
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as patches

DATA_FILE = "Material and Energy List.json"

class MaterialAddDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Add Material")
        self.geometry("400x480") 
        self.result = None

        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # 1. Name
        ttk.Label(main_frame, text="Material Name:").pack(anchor='w', pady=(0, 5))
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.pack(anchor='w', pady=(0, 15))

        # 2. Structure
        ttk.Label(main_frame, text="Structure Type:").pack(anchor='w', pady=(0, 5))
        self.structure_var = tk.StringVar(value="Cubic")
        self.struct_combo = ttk.Combobox(main_frame, textvariable=self.structure_var, state="readonly", width=27)
        self.struct_combo['values'] = ("Cubic", "Tetragonal", "Hexagonal", "Orthorhombic", "Rhombohedral", "Monoclinic", "Triclinic")
        self.struct_combo.pack(anchor='w', pady=(0, 15))
        self.struct_combo.bind("<<ComboboxSelected>>", self._sync_values) 

        # 3. Lattice Parameters
        ttk.Label(main_frame, text="Lattice Parameters:", font=("Arial", 10, "bold")).pack(anchor='w', pady=(0, 5))
        
        frame_abc = ttk.Frame(main_frame)
        frame_abc.pack(anchor='w', pady=2)
        self.entries_abc = {}
        for i, label in enumerate(['a', 'b', 'c']):
            ttk.Label(frame_abc, text=f"{label} (Å):").grid(row=0, column=i*2, padx=(0, 5), sticky='w')
            entry = ttk.Entry(frame_abc, width=7)
            entry.grid(row=0, column=i*2+1, padx=(0, 15), sticky='w')
            if label == 'a':
                entry.bind("<KeyRelease>", self._sync_values)
            self.entries_abc[label] = entry

        frame_ang = ttk.Frame(main_frame)
        frame_ang.pack(anchor='w', pady=10)
        self.entries_ang = {}
        for i, label in enumerate(['α', 'β', 'γ']):
            lbl_key = "alpha" if label == 'α' else "beta" if label == 'β' else "gamma"
            ttk.Label(frame_ang, text=f"{label} (°):").grid(row=0, column=i*2, padx=(0, 5), sticky='w')
            entry = ttk.Entry(frame_ang, width=7)
            entry.grid(row=0, column=i*2+1, padx=(0, 15), sticky='w')
            self.entries_ang[lbl_key] = entry

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(anchor='w', pady=20)
        ttk.Button(btn_frame, text="OK", command=self.on_ok).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="left")

        # Initial Sync
        self._sync_values()

    def _sync_values(self, event=None):
        struc = self.structure_var.get()
        for e in self.entries_abc.values(): e.config(state='normal')
        for e in self.entries_ang.values(): e.config(state='normal')

        def get_v(entry):
            try: return entry.get()
            except: return ""

        def set_v(entry, val, lock=True):
            entry.config(state='normal')
            entry.delete(0, tk.END)
            entry.insert(0, str(val))
            if lock:
                entry.config(state='readonly')

        a_val = get_v(self.entries_abc['a'])

        if struc == "Cubic":
            if a_val: 
                set_v(self.entries_abc['b'], a_val, lock=True)
                set_v(self.entries_abc['c'], a_val, lock=True)
            else:
                self.entries_abc['b'].delete(0, tk.END); self.entries_abc['b'].config(state='readonly')
                self.entries_abc['c'].delete(0, tk.END); self.entries_abc['c'].config(state='readonly')
            set_v(self.entries_ang['alpha'], 90, lock=True)
            set_v(self.entries_ang['beta'], 90, lock=True)
            set_v(self.entries_ang['gamma'], 90, lock=True)

        elif struc == "Tetragonal":
            if a_val: set_v(self.entries_abc['b'], a_val, lock=True)
            else: self.entries_abc['b'].delete(0, tk.END); self.entries_abc['b'].config(state='readonly')
            set_v(self.entries_ang['alpha'], 90, lock=True)
            set_v(self.entries_ang['beta'], 90, lock=True)
            set_v(self.entries_ang['gamma'], 90, lock=True)

        elif struc == "Hexagonal":
            if a_val: set_v(self.entries_abc['b'], a_val, lock=True)
            else: self.entries_abc['b'].delete(0, tk.END); self.entries_abc['b'].config(state='readonly')
            set_v(self.entries_ang['alpha'], 90, lock=True)
            set_v(self.entries_ang['beta'], 90, lock=True)
            set_v(self.entries_ang['gamma'], 120, lock=True)

        elif struc == "Orthorhombic":
            set_v(self.entries_ang['alpha'], 90, lock=True)
            set_v(self.entries_ang['beta'], 90, lock=True)
            set_v(self.entries_ang['gamma'], 90, lock=True)

        elif struc == "Rhombohedral":
            if a_val: 
                set_v(self.entries_abc['b'], a_val, lock=True)
                set_v(self.entries_abc['c'], a_val, lock=True)
            else:
                self.entries_abc['b'].delete(0, tk.END); self.entries_abc['b'].config(state='readonly')
                self.entries_abc['c'].delete(0, tk.END); self.entries_abc['c'].config(state='readonly')
            
            alpha_val = get_v(self.entries_ang['alpha'])
            if alpha_val:
                set_v(self.entries_ang['beta'], alpha_val, lock=True)
                set_v(self.entries_ang['gamma'], alpha_val, lock=True)
            else:
                self.entries_ang['beta'].delete(0, tk.END); self.entries_ang['beta'].config(state='readonly')
                self.entries_ang['gamma'].delete(0, tk.END); self.entries_ang['gamma'].config(state='readonly')
            self.entries_ang['alpha'].bind("<KeyRelease>", self._sync_values)

        elif struc == "Monoclinic":
            set_v(self.entries_ang['alpha'], 90, lock=True)
            set_v(self.entries_ang['gamma'], 90, lock=True)

    def on_ok(self):
        name = self.name_entry.get().strip()
        struc = self.structure_var.get()
        
        def get_val(entry, default=0.0):
            val = entry.get().strip()
            if not val: return default
            return float(val)

        try:
            self._sync_values()
            a = get_val(self.entries_abc['a'])
            b = get_val(self.entries_abc['b'], a)
            c = get_val(self.entries_abc['c'], a)
            alpha = get_val(self.entries_ang['alpha'], 90.0)
            beta = get_val(self.entries_ang['beta'], 90.0)
            gamma = get_val(self.entries_ang['gamma'], 90.0 if struc != "Hexagonal" else 120.0)

            params = [a, b, c, alpha, beta, gamma]
            self.result = {"name": name, "params": params, "structure": struc}
            self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid number format.")


class EnergyAddDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Add Energy")
        self.geometry("300x200")
        self.result = None

        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(main_frame, text="Energy Label (Name):").pack(anchor='w', pady=(0, 5))
        self.name_entry = ttk.Entry(main_frame, width=25)
        self.name_entry.pack(anchor='w', pady=(0, 15))

        ttk.Label(main_frame, text="Energy Value (eV):").pack(anchor='w', pady=(0, 5))
        self.value_entry = ttk.Entry(main_frame, width=15)
        self.value_entry.pack(anchor='w', pady=(0, 10))

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(anchor='w', pady=10)
        ttk.Button(btn_frame, text="OK", command=self.on_ok).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="left")

    def on_ok(self):
        name = self.name_entry.get().strip()
        val_str = self.value_entry.get().strip()
        if not name or not val_str: return
        try:
            self.result = {"name": name, "value": float(val_str)}
            self.destroy()
        except: messagebox.showerror("Error", "Invalid number.")


class DiffractionCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Diffraction Angle Calculator (All Systems)")
        self.root.geometry("1250x950")

        self.load_data()

        main_frame = ttk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_frame, width=450)
        left_frame.pack(side="left", fill="y", padx=5, pady=5)
        
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        # 1. Material
        frame_mat = ttk.LabelFrame(left_frame, text="Material List", padding=(10, 5))
        frame_mat.pack(fill="x", pady=5)
        self.combo_material = ttk.Combobox(frame_mat, state="readonly", width=25)
        self.combo_material.pack(side="left", fill="x", expand=True, padx=5)
        self.combo_material.bind("<<ComboboxSelected>>", self.on_material_select)
        ttk.Button(frame_mat, text="+", width=3, command=self.add_material).pack(side="left", padx=2)
        ttk.Button(frame_mat, text="-", width=3, command=self.delete_material).pack(side="left", padx=2)

        # 2. Structure
        frame_struct = ttk.LabelFrame(left_frame, text="Structure Type", padding=(10, 5))
        frame_struct.pack(fill="x", pady=5)
        self.structure_var = tk.StringVar(value="Cubic")
        self.struct_combo_main = ttk.Combobox(frame_struct, textvariable=self.structure_var, state="readonly")
        self.struct_combo_main['values'] = ("Cubic", "Tetragonal", "Hexagonal", "Orthorhombic", "Rhombohedral", "Monoclinic", "Triclinic")
        self.struct_combo_main.pack(fill="x")
        self.struct_combo_main.bind("<<ComboboxSelected>>", self._sync_values)

        # 3. Lattice Params
        frame_lattice = ttk.LabelFrame(left_frame, text="Lattice Parameters (Å, °)", padding=(10, 5))
        frame_lattice.pack(fill="x", pady=5)
        self.entries_lattice = {}
        
        frame_abc = ttk.Frame(frame_lattice)
        frame_abc.pack()
        for i, label in enumerate(['a', 'b', 'c']):
            ttk.Label(frame_abc, text=f"{label}:").grid(row=0, column=i*2, padx=2)
            entry = ttk.Entry(frame_abc, width=6)
            entry.grid(row=0, column=i*2+1, padx=2)
            if label == 'a': entry.bind("<KeyRelease>", self._sync_values)
            self.entries_lattice[label] = entry
        
        frame_ang = ttk.Frame(frame_lattice)
        frame_ang.pack(pady=5)
        for i, label in enumerate(['α', 'β', 'γ']):
            key = "alpha" if label == 'α' else "beta" if label == 'β' else "gamma"
            ttk.Label(frame_ang, text=f"{label}:").grid(row=0, column=i*2, padx=2)
            entry = ttk.Entry(frame_ang, width=6)
            entry.grid(row=0, column=i*2+1, padx=2)
            self.entries_lattice[key] = entry
            if key == 'alpha': entry.bind("<KeyRelease>", self._sync_values)

        # 4. Energy
        frame_energy = ttk.LabelFrame(left_frame, text="Energy (eV)", padding=(10, 5))
        frame_energy.pack(fill="x", pady=5)
        frame_en_top = ttk.Frame(frame_energy)
        frame_en_top.pack(fill="x")
        self.combo_energy = ttk.Combobox(frame_en_top, state="readonly", width=18)
        self.combo_energy.pack(side="left", padx=2)
        self.combo_energy.bind("<<ComboboxSelected>>", self.on_energy_select)
        ttk.Button(frame_en_top, text="+", width=2, command=self.add_energy).pack(side="left")
        ttk.Button(frame_en_top, text="-", width=2, command=self.delete_energy).pack(side="left")
        self.entry_energy = ttk.Entry(frame_energy)
        self.entry_energy.pack(fill="x", pady=5)

        # 5. Q Vectors
        frame_q = ttk.LabelFrame(left_frame, text="Target Q (H K L)", padding=(10, 5))
        frame_q.pack(fill="x", pady=5)
        self.entries_q = {}
        for i, l in enumerate(['H', 'K', 'L']):
            ttk.Label(frame_q, text=f"{l}:").grid(row=0, column=i*2, padx=2)
            e = ttk.Entry(frame_q, width=6); e.grid(row=0, column=i*2+1, padx=2); self.entries_q[l] = e
        self.entries_q['H'].insert(0, "-1"); self.entries_q['K'].insert(0, "0"); self.entries_q['L'].insert(0, "1")

        frame_qref = ttk.LabelFrame(left_frame, text="Surface Normal (H K L)", padding=(10, 5))
        frame_qref.pack(fill="x", pady=5)
        self.entries_ref = {}
        for i, l in enumerate(['H', 'K', 'L']):
            ttk.Label(frame_qref, text=f"{l}:").grid(row=0, column=i*2, padx=2)
            e = ttk.Entry(frame_qref, width=6); e.grid(row=0, column=i*2+1, padx=2); self.entries_ref[l] = e
        self.entries_ref['H'].insert(0, "0"); self.entries_ref['K'].insert(0, "0"); self.entries_ref['L'].insert(0, "1")

        # 6. Calculate
        frame_calc = ttk.Frame(left_frame)
        frame_calc.pack(fill='x', pady=10)
        self.flip_alpha_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame_calc, text="Flip Alpha Sign", variable=self.flip_alpha_var, command=self.calculate).pack()
        ttk.Button(frame_calc, text="Calculate Angles", command=self.calculate).pack(pady=5, ipadx=10)

        # 7. Result
        frame_txt = ttk.LabelFrame(left_frame, text="Results", padding=(10, 5))
        frame_txt.pack(fill="both", expand=True)
        self.result_text = tk.Text(frame_txt, height=8, width=40, state='disabled', bg="#f0f0f0", font=("Consolas", 10))
        self.result_text.pack(fill="both", expand=True)

        # Visualization
        self.fig = Figure(figsize=(7, 7.5), dpi=100)
        self.ax = self.fig.add_axes([0.05, 0.1, 0.9, 0.85])
        self.ax.axis('off')
        
        self.fig.text(0.95, 0.02, "Made by HSP", fontsize=20, color='gray', ha='right', va='bottom')
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        self.update_energy_combo()
        self.update_material_combo()
        self._sync_values() 

    # --- MAIN LOGIC for Main Window ---
    def _sync_values(self, event=None):
        """Main Window Sync Logic: Updates dependent fields based on structure."""
        struc = self.structure_var.get()
        for e in self.entries_lattice.values(): e.config(state='normal')

        def get_v(key):
            try: return self.entries_lattice[key].get()
            except: return ""
        def set_v(key, val, lock=True):
            self.entries_lattice[key].config(state='normal')
            self.entries_lattice[key].delete(0, tk.END)
            self.entries_lattice[key].insert(0, str(val))
            if lock: self.entries_lattice[key].config(state='readonly')

        a_val = get_v('a')

        if struc == "Cubic":
            if a_val: set_v('b', a_val); set_v('c', a_val)
            else: 
                self.entries_lattice['b'].delete(0, tk.END); self.entries_lattice['b'].config(state='readonly')
                self.entries_lattice['c'].delete(0, tk.END); self.entries_lattice['c'].config(state='readonly')
            set_v('alpha', 90); set_v('beta', 90); set_v('gamma', 90)

        elif struc == "Tetragonal":
            if a_val: set_v('b', a_val)
            else: self.entries_lattice['b'].delete(0, tk.END); self.entries_lattice['b'].config(state='readonly')
            set_v('alpha', 90); set_v('beta', 90); set_v('gamma', 90)

        elif struc == "Hexagonal":
            if a_val: set_v('b', a_val)
            else: self.entries_lattice['b'].delete(0, tk.END); self.entries_lattice['b'].config(state='readonly')
            set_v('alpha', 90); set_v('beta', 90); set_v('gamma', 120)

        elif struc == "Orthorhombic":
            set_v('alpha', 90); set_v('beta', 90); set_v('gamma', 90)

        elif struc == "Rhombohedral":
            if a_val: set_v('b', a_val); set_v('c', a_val)
            else:
                self.entries_lattice['b'].delete(0, tk.END); self.entries_lattice['b'].config(state='readonly')
                self.entries_lattice['c'].delete(0, tk.END); self.entries_lattice['c'].config(state='readonly')
            
            alpha_val = get_v('alpha')
            if alpha_val: set_v('beta', alpha_val); set_v('gamma', alpha_val)
            else:
                self.entries_lattice['beta'].delete(0, tk.END); self.entries_lattice['beta'].config(state='readonly')
                self.entries_lattice['gamma'].delete(0, tk.END); self.entries_lattice['gamma'].config(state='readonly')

        elif struc == "Monoclinic":
            set_v('alpha', 90); set_v('gamma', 90)

    def load_data(self):
        default = {"materials": {}, "energies": {"Cu K alpha1 (8048 eV)": 8048.0}}
        self.data = default
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f: 
                    loaded = json.load(f)
                    if "materials" in loaded: self.data["materials"] = loaded["materials"]
                    if "energies" in loaded: 
                        self.data["energies"] = loaded["energies"]
                        if "Cu K alpha1 (8048 eV)" not in self.data["energies"]:
                             self.data["energies"]["Cu K alpha1 (8048 eV)"] = 8048.0
            except: pass

    def save_data(self):
        with open(DATA_FILE, "w") as f: json.dump(self.data, f, indent=4)

    def update_material_combo(self): self.combo_material['values'] = list(self.data['materials'].keys())
    
    def on_material_select(self, event):
        name = self.combo_material.get()
        if name in self.data['materials']:
            mat = self.data['materials'][name]
            if isinstance(mat, list): # Legacy
                a, b, c = mat; alpha, beta, gamma = 90, 90, 90; struc = "Orthorhombic"
            else:
                p = mat["params"]
                if len(p) == 3: a,b,c = p; alpha,beta,gamma = 90,90,90
                else: a,b,c,alpha,beta,gamma = p
                struc = mat["structure"]
            
            self.structure_var.set(struc)
            vals = {'a':a, 'b':b, 'c':c, 'alpha':alpha, 'beta':beta, 'gamma':gamma}
            for k, v in vals.items():
                self.entries_lattice[k].config(state='normal')
                self.entries_lattice[k].delete(0, tk.END)
                self.entries_lattice[k].insert(0, str(v))
            
            self._sync_values()

    def add_material(self):
        d = MaterialAddDialog(self.root)
        self.root.wait_window(d)
        if d.result:
            self.data['materials'][d.result['name']] = d.result
            self.save_data(); self.update_material_combo(); self.combo_material.set(d.result['name']); self.on_material_select(None)

    def delete_material(self):
        name = self.combo_material.get()
        if name and messagebox.askyesno("Delete", "Delete?"):
            del self.data['materials'][name]; self.save_data(); self.update_material_combo()

    def update_energy_combo(self):
        self.combo_energy['values'] = list(self.data['energies'].keys())
        if self.data['energies']: self.combo_energy.current(0); self.on_energy_select(None)
    def on_energy_select(self, event):
        self.entry_energy.delete(0, tk.END); self.entry_energy.insert(0, str(self.data['energies'][self.combo_energy.get()]))
    def add_energy(self):
        d = EnergyAddDialog(self.root)
        self.root.wait_window(d)
        if d.result:
            self.data['energies'][d.result['name']] = d.result['value']
            self.save_data(); self.update_energy_combo(); self.combo_energy.set(d.result['name']); self.on_energy_select(None)
    def delete_energy(self):
        n = self.combo_energy.get(); 
        if n: del self.data['energies'][n]; self.save_data(); self.update_energy_combo()

    def calculate(self):
        try:
            struc = self.structure_var.get()
            E = float(self.entry_energy.get())
            
            def get_p(key, fallback=None):
                val_str = self.entries_lattice[key].get()
                if not val_str and fallback is not None: return fallback
                return float(val_str)

            self._sync_values() 

            a = get_p('a')
            b = get_p('b')
            c = get_p('c')
            alpha = get_p('alpha')
            beta = get_p('beta')
            gamma = get_p('gamma')

            h = float(self.entries_q['H'].get()); k = float(self.entries_q['K'].get()); l = float(self.entries_q['L'].get())
            hr = float(self.entries_ref['H'].get()); kr = float(self.entries_ref['K'].get()); lr = float(self.entries_ref['L'].get())

            ar, br, gr = np.radians([alpha, beta, gamma])

            # General Metric Tensor
            G = np.array([
                [a**2, a*b*np.cos(gr), a*c*np.cos(br)],
                [b*a*np.cos(gr), b**2, b*c*np.cos(ar)],
                [c*a*np.cos(br), c*b*np.cos(ar), c**2]
            ])
            
            try: G_star = np.linalg.inv(G)
            except: messagebox.showerror("Error", "Singular Matrix"); return

            def calc_d(H, K, L):
                Q_vec = np.array([H, K, L])
                return 1 / np.sqrt(Q_vec.T @ G_star @ Q_vec)

            d = calc_d(h, k, l)
            dr = calc_d(hr, kr, lr)

            Q1 = np.array([h, k, l]); Q2 = np.array([hr, kr, lr])
            cos_alpha = np.clip(d * dr * (Q1.T @ G_star @ Q2), -1.0, 1.0)
            alpha_deg = np.degrees(np.arccos(cos_alpha))

            wavelength = (1239.8 / E) * 10
            sin_theta = wavelength / (2 * d)
            if sin_theta > 1: self.show_error(f"Impossible geometry\nL={wavelength:.2f}, 2d={2*d:.2f}"); return

            theta_deg = np.degrees(np.arcsin(sin_theta))
            tth_deg = 2 * theta_deg

            if l < lr: alpha_deg = -alpha_deg
            if self.flip_alpha_var.get(): alpha_deg = -alpha_deg
            th_phys = theta_deg - alpha_deg

            if th_phys < 0:
                messagebox.showwarning("Warning", "Calculated Theta angle is negative.")
            if th_phys > tth_deg:
                messagebox.showwarning("Warning", "Calculated Theta angle is larger than 2Theta.")

            # [Modified] "Alpha (Interplanar angle)" text string
            res = (f"[{struc}]\n" + "-"*30 + "\n"
                   f"Lambda : {wavelength:.4f} A\n"
                   f"2Theta : {tth_deg:.4f} deg\n"
                   f"Theta  : {th_phys:.4f} deg (phi and chi fixed)\n"
                   f"Alpha (Interplanar angle) : {alpha_deg:.4f} deg")
            if tth_deg >= 180: res += "\nWARNING: Backscattering!"

            self.result_text.config(state='normal'); self.result_text.delete(1.0, tk.END); self.result_text.insert(tk.END, res); self.result_text.config(state='disabled')
            self.draw_diagram(th_phys, tth_deg, alpha_deg)

        except Exception as e: messagebox.showerror("Error", str(e))

    def show_error(self, msg):
        self.result_text.config(state='normal'); self.result_text.delete(1.0, tk.END); self.result_text.insert(tk.END, "Error:\n"+msg); self.result_text.config(state='disabled')
        self.ax.clear(); self.ax.axis('off'); self.canvas.draw()

    def draw_diagram(self, theta_phys, two_theta, alpha):
        self.ax.clear()
        self.ax.axis('off')
        
        # Header Title in Draw Diagram only
        self.ax.text(0, 3.2, r"$\phi$ and $\chi$ fixed mode", fontsize=16, ha='center', va='bottom', fontname='Times New Roman')

        COL_INCIDENT = "#006400"; COL_OUTGOING = "#D32F2F"; COL_Q = "#0000FF"; COL_THETA = "#006400"
        
        # Incident
        self.ax.arrow(2.2, 0, -2.0, 0, head_width=0.08, head_length=0.1, fc=COL_INCIDENT, ec=COL_INCIDENT, lw=3, zorder=5)
        self.ax.text(2.2, -0.2, "Incident", color=COL_INCIDENT, fontsize=12, ha='right', va='top')
        self.ax.plot([0, -2.5], [0, 0], color='black', linestyle=':', lw=1.5, zorder=1)

        # Outgoing
        out_rad = np.radians(180 - two_theta)
        dx = 1.5 * np.cos(out_rad); dy = 1.5 * np.sin(out_rad)
        self.ax.arrow(0, 0, dx, dy, head_width=0.08, head_length=0.1, fc=COL_OUTGOING, ec=COL_OUTGOING, lw=3, zorder=5)
        self.ax.text(dx*0.6, dy*0.6 + 0.3, "Outgoing", color=COL_OUTGOING, fontsize=12, ha='center', va='bottom')

        # Detector
        dex = dx * 1.1; dey = dy * 1.1
        self.ax.add_patch(patches.Rectangle((dex - 0.075, dey - 0.3), 0.15, 0.6, angle=np.degrees(out_rad), rotation_point='center', fc='gray', ec='black', lw=1.5, zorder=4))
        self.ax.text(dex + 0.2, dey, "Detector", fontsize=11, ha='left', va='center')

        # Specimen
        tilt_rad = np.radians(-theta_phys)
        self.ax.add_patch(patches.Rectangle((-0.25, -0.075), 0.5, 0.15, angle=np.degrees(tilt_rad), rotation_point='center', fc='#5F9EA0', ec='black', lw=1, alpha=0.9, zorder=3))

        # Vectors
        norm_rad = tilt_rad + np.pi/2
        nx, ny = 1.1 * np.cos(norm_rad), 1.1 * np.sin(norm_rad)
        self.ax.plot([0, nx], [0, ny], color='gray', linestyle='--', lw=1.5)
        self.ax.text(nx*1.2, ny*1.2, "Surface Normal", color='gray', fontsize=11, ha='center', va='bottom')

        q_angle_rad = norm_rad + np.radians(alpha)
        qx, qy = 1.0 * np.cos(q_angle_rad), 1.0 * np.sin(q_angle_rad)
        self.ax.arrow(0, 0, qx, qy, head_width=0.05, head_length=0.08, fc=COL_Q, ec=COL_Q, lw=2, ls='-', zorder=4)
        self.ax.text(qx + 0.2, qy, "Target Q", color=COL_Q, fontsize=11, ha='left', va='center')

        # 2Theta Arc (Outer)
        mid_angle_rad = np.radians(180 - two_theta/2)
        arc_2th_dia = 2.0 
        self.ax.add_patch(patches.Arc((0,0), arc_2th_dia, arc_2th_dia, angle=0, theta1=180-two_theta, theta2=180, color='black', lw=1))
        tx = (arc_2th_dia/2 + 0.15) * np.cos(mid_angle_rad) - 0.3
        ty = (arc_2th_dia/2 + 0.15) * np.sin(mid_angle_rad) + 0.1
        self.ax.text(tx, ty, fr"$\mathbf{{2\theta \approx {two_theta:.3f}^\circ}}$", fontsize=11, ha='right')

        # Theta Arc (Inner)
        if abs(theta_phys) > 0.1:
            surf_ext_angle = 180 + np.degrees(tilt_rad)
            surf_ext_x = 1.5 * np.cos(np.radians(surf_ext_angle)); surf_ext_y = 1.5 * np.sin(np.radians(surf_ext_angle))
            self.ax.plot([0, surf_ext_x], [0, surf_ext_y], color=COL_THETA, linestyle='--', lw=1.5)
            
            th1 = min(180, surf_ext_angle); th2 = max(180, surf_ext_angle)
            arc_th_dia = 1.3 
            self.ax.add_patch(patches.Arc((0,0), arc_th_dia, arc_th_dia, angle=0, theta1=th1, theta2=th2, color=COL_THETA, lw=1))
            
            mid_th = np.radians((th1 + th2)/2)
            thx = (arc_th_dia/2 + 0.2) * np.cos(mid_th)
            thy = (arc_th_dia/2 + 0.2) * np.sin(mid_th)
            self.ax.text(thx, thy, fr"$\mathbf{{\theta \approx {theta_phys:.3f}^\circ}}$", fontsize=10, color=COL_THETA, ha='right')

        # Alpha Arc
        if abs(alpha) > 0.5:
            ang1 = np.degrees(norm_rad); ang2 = np.degrees(q_angle_rad)
            self.ax.add_patch(patches.Arc((0,0), 0.8, 0.8, angle=0, theta1=min(ang1, ang2), theta2=max(ang1, ang2), color='blue', lw=1))
            mid_alpha = np.radians((ang1+ang2)/2)
            ax_pos = 0.6 * np.cos(mid_alpha); ay_pos = 0.6 * np.sin(mid_alpha)
            self.ax.text(ax_pos, ay_pos, rf"$\mathbf{{\alpha={alpha:.3f}^\circ}}$", fontsize=10, color='blue', ha='center')

        self.ax.set_xlim(-3.0, 3.0) 
        self.ax.set_ylim(-2.8, 3.5)
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = DiffractionCalculatorApp(root)
    root.mainloop()