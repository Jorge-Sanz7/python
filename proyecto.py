import customtkinter as ctk
import pandas as pd
from tkinter import ttk, messagebox
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AppFinal(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Gestión y Análisis de Datos")
        self.geometry("1100x700")
        self.preparar_archivos()
        self.df = pd.read_csv("datos.csv")
        self.mostrar_login()

    # Crea el CSV y el archivo de usuarios si no existen
    def preparar_archivos(self):
        if not os.path.exists("usuarios.txt"):
            with open("usuarios.txt", "w") as f: f.write("admin,1234\nuser,pass")
        if not os.path.exists("datos.csv"):
            data = {
                "ID": range(1, 11),
                "Ciudad": ["CDMX", "MTY", "GDL", "PUE", "TIJ", "LEON", "CUU", "MER", "CUN", "QRO"],
                "Poblacion": [9.2, 5.3, 1.5, 1.6, 1.9, 1.7, 0.9, 1.1, 0.8, 1.2],
                "Camaras": [1500, 800, 600, 400, 700, 300, 450, 200, 350, 500],
                "Riesgo": [5, 6, 4, 3, 8, 5, 2, 1, 4, 2]
            }
            pd.DataFrame(data).to_csv("datos.csv", index=False)

    # Crea la interfaz de acceso inicial
    def mostrar_login(self):
        self.login_frame = ctk.CTkFrame(self)
        self.login_frame.pack(pady=100, padx=100, fill="both", expand=True)
        ctk.CTkLabel(self.login_frame, text="Acceso al Sistema", font=("Arial", 25)).pack(pady=20)
        self.u_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Usuario", width=250)
        self.u_entry.pack(pady=10)
        self.p_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Password", show="*", width=250)
        self.p_entry.pack(pady=10)
        ctk.CTkButton(self.login_frame, text="Entrar", command=self.validar).pack(pady=20)

    # Comprueba credenciales y destruye el login si es correcto
    def validar(self):
        u, p = self.u_entry.get(), self.p_entry.get()
        try:
            with open("usuarios.txt", "r") as f:
                valid = any(line.strip().split(",") == [u, p] for line in f)
            if valid:
                self.login_frame.destroy()
                self.configurar_dashboard()
            else:
                messagebox.showerror("Error", "Usuario o clave incorrectos")
        except:
            messagebox.showerror("Error", "Error al leer usuarios.txt")

    # Divide la pantalla en menú (izquierda) y resultados (derecha)
    def configurar_dashboard(self):
        self.menu = ctk.CTkFrame(self, width=220)
        self.menu.pack(side="left", fill="y", padx=5, pady=5)
        self.vista = ctk.CTkFrame(self)
        self.vista.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        self.crear_botones()

    # Crea los 10 botones de consultas y gráficas
    def crear_botones(self):
        ops = [
            ("Pob > 5M", lambda: self.query(self.df[self.df['Poblacion'] > 5])),
            ("Riesgo Alto (>=7)", lambda: self.query(self.df[self.df['Riesgo'] >= 7])),
            ("Top 3 Cámaras", lambda: self.query(self.df.nlargest(3, 'Camaras'))),
            ("Pob < 1.5M", lambda: self.query(self.df[self.df['Poblacion'] < 1.5])),
            ("Bajo Riesgo (<4)", lambda: self.query(self.df[self.df['Riesgo'] < 4])),
            ("Lista por ID", lambda: self.query(self.df.sort_values("ID"))),
            ("Ciudades con 'C'", lambda: self.query(self.df[self.df['Ciudad'].str.contains("C")])),
            ("Pob Entre 1 y 2M", lambda: self.query(self.df[self.df['Poblacion'].between(1, 2)])),
            ("Orden Alfabético", lambda: self.query(self.df.sort_values("Ciudad"))),
            ("📊 VER GRÁFICA", self.mostrar_grafica)
        ]
        for t, c in ops:
            btn_color = "#1f538d" if "GRÁFICA" in t else None
            ctk.CTkButton(self.menu, text=t, command=c, fg_color=btn_color).pack(pady=3, padx=10, fill="x")

    # Limpia el frame derecho y dibuja una tabla con los resultados
    def query(self, res):
        for w in self.vista.winfo_children(): w.destroy()
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", borderwidth=0)
        
        t = ttk.Treeview(self.vista, columns=list(res.columns), show='headings')
        for col in res.columns:
            t.heading(col, text=col)
            t.column(col, width=100, anchor="center")
        
        for _, r in res.iterrows():
            t.insert("", "end", values=list(r))
        t.pack(fill="both", expand=True, padx=10, pady=10)

    # Genera la gráfica de barras y la integra en el frame de la derecha
    def mostrar_grafica(self):
        for w in self.vista.winfo_children(): w.destroy()
        
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        ax.bar(self.df['Ciudad'], self.df['Poblacion'], color='#3a7ebf')
        ax.set_title('Población por Ciudad', color='white')
        
        # Estética de la gráfica para modo oscuro
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        plt.xticks(rotation=45)
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.vista)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

if __name__ == "__main__":
    AppFinal().mainloop()