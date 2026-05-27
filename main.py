import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import heapq
import math

class RoutingApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Simulador de Algoritmos de Enrutamiento")
        self.master.geometry("750x750")

        self.graph = {}
        self.node_positions = {}
        self.node_count = 0
        self.node_radius = 15
        self.algorithm = tk.StringVar(value="Dijkstra")
        self.ubicaciones_peru = {
        "Amazonas": (248, 200),
        "Ancash": (260, 350),
        "Apurimac": (424, 520),
        "Arequipa": (450, 590),
        "Ayacucho": (380, 530),
        "Cajamarca": (228, 265),
        "Cusco": (470, 500),
        "Huancavelica": (350, 490),
        "Huanuco": (315, 360),
        "Ica": (330, 530),
        "Junin": (355, 430),
        "La Libertad": (228, 305),
        "Lambayeque": (190, 250),
        "Lima": (300, 450),
        "Loreto": (370, 150),
        "Madre de Dios": (520, 450),
        "Moquegua": (502, 625),
        "Pasco": (350, 390),
        "Piura": (170, 205),
        "Puno": (525, 550),
        "San Martin": (295, 280),
        "Tacna": (522, 655),
        "Tumbes": (160, 150),
        "Ucayali": (410, 370)
    }

        self.bg_image = Image.open("fondo.png")
        self.bg_image = self.bg_image.resize((750, 750)) 
        self.tk_bg_image = ImageTk.PhotoImage(self.bg_image)
        self.canvas = tk.Canvas(self.master, width=750, height=750)
        self.canvas.grid(row=0, column=1, rowspan=10, padx=10, pady=10)
        self.canvas.create_image(0, 0, image=self.tk_bg_image, anchor="nw") 

        self.setup_ui()

    def setup_ui(self):

        frame_nodo = tk.Frame(self.master, bg="#555555", padx=10, pady=10)
        frame_nodo.grid(row=0, column=0, columnspan=3, pady=10, sticky="w")
        tk.Label(frame_nodo, text="Nombre del nodo:", bg="#555555", fg="white").grid(row=0, column=0, sticky="e", pady=2)
        self.node_entry = tk.Entry(frame_nodo, width=18)
        self.node_entry.grid(row=0, column=1, padx=5, pady=2)
        tk.Button(frame_nodo, text="Agregar nodo", command=self.add_node, bg="darkgreen", fg="white").grid(row=0, column=2, padx=5)
        tk.Button(frame_nodo, text="Eliminar nodo", command=self.delete_node, bg="darkred", fg="white").grid(row=1, column=0, columnspan=3, pady=5)

        frame_conexion = tk.Frame(self.master, bg="#555555", padx=10, pady=10)
        frame_conexion.grid(row=1, column=0, columnspan=3, pady=10, sticky="w")
        tk.Label(frame_conexion, text="Nodo A:", bg="#555555", fg="white").grid(row=0, column=0, sticky="e", pady=2)
        self.edge_node_a = tk.Entry(frame_conexion, width=10)
        self.edge_node_a.grid(row=0, column=1, padx=5, pady=2)
        tk.Label(frame_conexion, text="Nodo B:", bg="#555555", fg="white").grid(row=1, column=0, sticky="e", pady=2)
        self.edge_node_b = tk.Entry(frame_conexion, width=10)
        self.edge_node_b.grid(row=1, column=1, padx=5, pady=2)
        tk.Label(frame_conexion, text="Peso:", bg="#555555", fg="white").grid(row=2, column=0, sticky="e", pady=2)
        self.edge_weight = tk.Entry(frame_conexion, width=10)
        self.edge_weight.grid(row=2, column=1, padx=5, pady=2)
        tk.Button(frame_conexion, text="Agregar conexión", command=self.add_edge, bg="darkorange", fg="white").grid(row=3, column=0, columnspan=2, pady=5)
       
        frame_algo = tk.Frame(self.master, bg="#555555", padx=10, pady=10)
        frame_algo.grid(row=4, column=0, columnspan=3, sticky="w", pady=10)
        tk.Label(frame_algo, text="Algoritmo:", bg="#555555", fg="white").grid(row=0, column=0, sticky="e", pady=2)
        algo_menu = ttk.Combobox(frame_algo, textvariable=self.algorithm, values=["Dijkstra", "Bellman-Ford"], state="readonly", width=18)
        algo_menu.set("Dijkstra")
        algo_menu.grid(row=0, column=1, padx=5, pady=2)


        frame_od = tk.Frame(self.master, bg="#555555", padx=10, pady=10)
        frame_od.grid(row=7, column=0, columnspan=3, pady=10, sticky="w")
        tk.Label(frame_od, text="ORIGEN:", bg="#555555", fg="white").grid(row=0, column=0, sticky="e", pady=2)
        self.start_entry = tk.Entry(frame_od, width=18)
        self.start_entry.grid(row=0, column=1, padx=5, pady=2)
        btn_calcular = tk.Button(frame_od, text="Calcular", bg="deepskyblue", fg="white", command=self.calculate_path)
        btn_calcular.grid(row=0, column=2, padx=5)
        tk.Label(frame_od, text="DESTINO:", bg="#555555", fg="white").grid(row=1, column=0, sticky="e", pady=2)
        self.end_entry = tk.Entry(frame_od, width=18)
        self.end_entry.grid(row=1, column=1, padx=5, pady=2)
        btn_borrar = tk.Button(frame_od, text="Borrar", bg="red", fg="white", command=self.clear_inputs)
        btn_borrar.grid(row=1, column=2, padx=5)
        self.result_label = tk.Label(self.master, text="", wraplength=250, justify="left", fg="blue")
        self.result_label.grid(row=8, column=0, columnspan=3, padx=10, sticky="w")


    def clear_inputs(self):
        self.start_entry.delete(0, tk.END)
        self.end_entry.delete(0, tk.END)
        self.result_label.config(text="")

    def delete_node(self):
        node = self.node_entry.get().strip()
        if node in self.graph:
            for neighbor in list(self.graph[node]):
                del self.graph[neighbor][node]
            del self.graph[node]
            del self.node_positions[node]

            self.redibujar_canvas()
            self.node_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Error", f"El nodo '{node}' no existe.")

    def add_node(self):
        node = self.node_entry.get().strip()
        if node and node not in self.graph:
            self.graph[node] = {}

            if node in self.ubicaciones_peru:
                x, y = self.ubicaciones_peru[node]
            else: 

                x = 100 + (self.node_count % 5) * 100
                y = 100 + (self.node_count // 5) * 100

            self.node_positions[node] = (x, y)
            self.canvas.create_oval(x - self.node_radius, y - self.node_radius,
                                    x + self.node_radius, y + self.node_radius,
                                    fill="lightgreen")
            self.canvas.create_text(x, y, text=node, font=("Arial", 10), anchor="center")
            self.node_count += 1
            self.node_entry.delete(0, tk.END)

    def redibujar_canvas(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.tk_bg_image, anchor="nw")

        for a in self.graph:
            for b in self.graph[a]:
                if a < b:
                    x1, y1 = self.node_positions[a]
                    x2, y2 = self.node_positions[b]
                    self.canvas.create_line(x1, y1, x2, y2)
                    self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(self.graph[a][b]), fill="black")
        for node, (x, y) in self.node_positions.items():
            self.canvas.create_oval(x - self.node_radius, y - self.node_radius,
                                    x + self.node_radius, y + self.node_radius,
                                    fill="lightgreen")
            self.canvas.create_text(x, y, text=node, font=("Arial", 10), anchor="center")            

    def add_edge(self):
        a = self.edge_node_a.get().strip()
        b = self.edge_node_b.get().strip()
        try:
            weight = float(self.edge_weight.get()) #PESO A DECIMAL
        except ValueError:
            messagebox.showerror("Error", "El peso debe ser un número.")
            return

        if a in self.graph and b in self.graph:
            self.graph[a][b] = weight

            if weight >= 0:
                self.graph[b][a] = weight

            x1, y1 = self.node_positions[a]
            x2, y2 = self.node_positions[b]
            control_x = (x1 + x2) / 2 + 20
            control_y = (y1 + y2) / 2 - 20
            self.canvas.create_line(x1, y1, control_x, control_y, x2, y2, smooth=True)
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(weight), fill="blue")

            self.edge_node_a.delete(0, tk.END)
            self.edge_node_b.delete(0, tk.END)
            self.edge_weight.delete(0, tk.END)

    def calculate_path(self):
        start = self.start_entry.get().strip()
        end = self.end_entry.get().strip()
        if start not in self.graph or end not in self.graph:
            messagebox.showerror("Error", "Nodos de origen y destino deben existir.")
            return

        algoritmo = self.algorithm.get().strip() # LEEr que algoritmo fue seleccionado

        import time
        start_time = time.perf_counter()


        if algoritmo == "Dijkstra":
            revisados = set()
            for u in self.graph:
                for v, peso in self.graph[u].items():
                    if (u, v) in revisados or (v, u) in revisados:
                        continue
                    if peso < 0:
                        messagebox.showerror("Error", "Dijkstra no permite pesos negativos. Usa Bellman-Ford.")
                        return
                    revisados.add((u, v))
                    
            distance, path = self.dijkstra(start, end)
        else:
            distance, path = self.bellman_ford(start, end)

        end_time = time.perf_counter()
        elapsed_time = (end_time - start_time) * 1000

        if path:
            self.result_label.config(text=f"Ruta: {' → '.join(path)}\nDistancia total: {distance:.2f}\nTiempo de cálculo: {elapsed_time:.4f} ms")
        else:
            self.result_label.config(text="No se encontró una ruta válida.\nTiempo de cálculo: {elapsed_ms:.4f} ms")
            

    def dijkstra(self, start, end):
        dist = {node: float('inf') for node in self.graph}
        dist[start] = 0
        prev = {}
        queue = [(0, start)]
        while queue:
            current_dist, current_node = heapq.heappop(queue)
            if current_node == end:
                break
            for neighbor, weight in self.graph[current_node].items():
                distance = current_dist + weight
                if distance < dist[neighbor]:
                    dist[neighbor] = distance
                    prev[neighbor] = current_node
                    heapq.heappush(queue, (distance, neighbor))
        if end not in prev:
            return float('inf'), []
        path = []
        node = end
        while node != start:
            path.insert(0, node)
            node = prev[node]
        path.insert(0, start)
        return dist[end], path

    def bellman_ford(self, start, end):

        if start == end:
            return 0, [start]
    
        dist = {node: float('inf') for node in self.graph}
        prev = {}
        dist[start] = 0
        for _ in range(len(self.graph) - 1):
            for u in self.graph:
                for v in self.graph[u]:
                    weight = self.graph[u][v]
                    if dist[u] != float('inf') and dist[u] + weight < dist[v]:
                        dist[v] = dist[u] + weight
                        prev[v] = u
                        
        for u in self.graph:
            for v in self.graph[u]:
                weight = self.graph[u][v]
                if dist[u] != float('inf') and dist[u] + weight < dist[v]:
                    messagebox.showerror("Error", "El grafo contiene un ciclo de peso negativo.")
                    return float('inf'), []
                
        if end not in dist or dist[end] == float('inf'):
            return float('inf'), []
        if end != start and end not in prev:
            return float('inf'), []
        
        path = []
        current = end
        while current != start:
            path.insert(0, current)
            if current not in prev:
                return float('inf'), [] 
            current = prev[current]
        path.insert(0, start)

        return dist[end], path

if __name__ == "__main__":
    root = tk.Tk()
    app = RoutingApp(root)
    root.mainloop()
