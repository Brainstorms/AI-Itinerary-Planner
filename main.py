import tkinter as tk
from tkinter import ttk, messagebox
import math
from ai_logic import AStarSearch  

# --- Main Application GUI ---

class ItineraryPlannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Tourist Itinerary Planner")
        self.geometry("900x550")
        self.configure(bg="#f0f0f0")

        # Define the world: cities, positions, and roads
        self.city_positions = self.get_city_positions()
        self.graph = self.get_graph()
        self.city_names = sorted(list(self.city_positions.keys()))
        
        # Setup the search algorithm (using the imported class)
        self.a_star_planner = AStarSearch(self.graph, self.heuristic)

        # Create GUI components
        self.setup_gui()
        self.draw_map()

    def get_city_positions(self):
        """Defines the (x, y) coordinates for drawing each city."""
        return {
            "Delhi": (100, 150),
            "Gurugram": (150, 300),
            "Panipat": (350, 120),
            "Hisar": (400, 500),
            "Greater Noida": (50, 450),
            "Karnal": (500, 350)
        }

    def get_graph(self):
        """Defines the graph of cities and road distances (costs)."""
        graph = {city: {} for city in self.city_positions}

        def add_edge(city1, city2):
            dist = self.calculate_distance(city1, city2)
            graph[city1][city2] = dist
            graph[city2][city1] = dist

        add_edge("Delhi", "Gurugram")
        add_edge("Delhi", "Panipat")
        add_edge("Gurugram", "Greater Noida")
        add_edge("Gurugram", "Hisar")
        add_edge("Panipat", "Karnal")
        add_edge("Karnal", "Hisar")
        add_edge("Greater Noida", "Hisar")
        
        return graph

    def calculate_distance(self, city1, city2):
        """Helper to get road distance (cost) between two cities."""
        pos1 = self.city_positions[city1]
        pos2 = self.city_positions[city2]
        # Using Euclidean distance for road cost for simplicity
        return int(math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2))

    def heuristic(self, city1, city2):
        """
        The Heuristic Function h(n).
        Estimates the cost from city1 to city2.
        The straight-line distance is a perfect "admissible" heuristic.
        """
        return self.calculate_distance(city1, city2)

    def setup_gui(self):
        """Creates the layout of the application."""
        
        # --- Control Panel (Right Side) ---
        control_frame = tk.Frame(self, width=250, bg="#f0f0f0")
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, expand=False, padx=20, pady=20)

        tk.Label(control_frame, text="AI Itinerary Planner", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

        # Start City
        tk.Label(control_frame, text="Start City:", font=("Arial", 11), bg="#f0f0f0").pack(anchor="w", pady=(10, 0))
        self.start_city_var = tk.StringVar(value=self.city_names[0])
        start_menu = ttk.Combobox(control_frame, textvariable=self.start_city_var, values=self.city_names, state="readonly")
        start_menu.pack(fill="x", pady=5)

        # End City
        tk.Label(control_frame, text="End City:", font=("Arial", 11), bg="#f0f0f0").pack(anchor="w", pady=(10, 0))
        self.end_city_var = tk.StringVar(value=self.city_names[1])
        end_menu = ttk.Combobox(control_frame, textvariable=self.end_city_var, values=self.city_names, state="readonly")
        end_menu.pack(fill="x", pady=5)

        # --- Algorithm Button ---
        a_star_button = tk.Button(control_frame, text="Find Shortest Path (A*)",
                                  font=("Arial", 10, "bold"), bg="#2a8f2e", fg="white",
                                  command=self.run_search)
        a_star_button.pack(fill="x", pady=(20, 5), ipady=5)
        
        # Clear Button
        clear_button = tk.Button(control_frame, text="Clear Map",
                                 font=("Arial", 10), bg="#888888", fg="white",
                                 command=self.clear_map)
        clear_button.pack(fill="x", pady=(5, 0), ipady=2)

        # --- Results Area ---
        tk.Label(control_frame, text="Itinerary Results:", font=("Arial", 11, "bold"), bg="#f0f0f0").pack(anchor="w", pady=(20, 0))
        self.results_text = tk.Text(control_frame, height=12, width=30, font=("Courier", 10), wrap="word", border=1, relief="solid")
        self.results_text.pack(fill="x", expand=True, pady=5)
        self.results_text.config(state="disabled")

        # --- Canvas (Left Side) ---
        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

    def draw_map(self):
        """Draws the initial map of cities and roads."""
        self.canvas.delete("all")
        
        # Draw all roads (edges) first (in grey)
        for city1, neighbors in self.graph.items():
            for city2 in neighbors:
                if city1 < city2: # Avoid drawing edges twice
                    self.draw_edge(city1, city2, color="#cccccc", width=2, tags="map")
        
        # Draw all cities (nodes) on top
        for city, (x, y) in self.city_positions.items():
            self.draw_city(city, x, y)
    
    def draw_city(self, city, x, y):
        self.canvas.create_oval(x-5, y-5, x+5, y+5, fill="blue", outline="blue", tags="map")
        self.canvas.create_text(x, y-10, text=city, font=("Arial", 9), anchor="s", tags="map")

    def draw_edge(self, city1, city2, color="red", width=2, tags="path"):
        """Draws a line between two cities."""
        pos1 = self.city_positions[city1]
        pos2 = self.city_positions[city2]
        self.canvas.create_line(pos1[0], pos1[1], pos2[0], pos2[1], fill=color, width=width, tags=tags)
        self.canvas.lower(tags) # Send to back so cities are on top
        self.canvas.tag_lower("map") # Send map to very back
    
    def clear_map(self):
        """Resets the map, clearing any paths or results."""
        self.canvas.delete("path")
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.config(state="disabled")
        
    def run_search(self):
        """Executes the A* search and displays the results."""
        self.clear_map()
        
        start_city = self.start_city_var.get()
        end_city = self.end_city_var.get()

        if start_city == end_city:
            messagebox.showwarning("Invalid Itinerary", "Start and End cities must be different.")
            return

        # Run the AI algorithm
        path, cost = self.a_star_planner.search(start_city, end_city)
        
        if path:
            # Draw the final optimal path
            for i in range(len(path) - 1):
                self.draw_edge(path[i], path[i+1], color="#2a8f2e", width=4, tags="path") # Green
            
            # Display text results
            self.show_results(path, cost)
        else:
            self.show_results(None, 0)

    def show_results(self, path, cost):
        """Updates the text box with the final itinerary."""
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        
        self.results_text.insert(tk.END, f"--- A* Search Results ---\n\n")
        
        if path:
            self.results_text.insert(tk.END, f"Total Distance: {cost:.0f} km\n\n")
            self.results_text.insert(tk.END, "Itinerary:\n")
            for i, city in enumerate(path):
                self.results_text.insert(tk.END, f"{i+1}. {city}\n")
        else:
            self.results_text.insert(tk.END, "No path found from\n")
            self.results_text.insert(tk.END, f"{self.start_city_var.get()} to {self.end_city_var.get()}.\n")
            
        self.results_text.config(state="disabled")

# --- Run the Application ---
if __name__ == "__main__":
    app = ItineraryPlannerApp()
    app.mainloop()
