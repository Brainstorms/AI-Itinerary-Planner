import heapq

# --- Core AI Search Algorithm ---
# This class implements the A* algorithm from your syllabus.
# A* = g(n) + h(n)
# g(n) = actual cost from start
# h(n) = heuristic (estimated) cost to goal
class AStarSearch:
    def __init__(self, graph, heuristic_func):
        self.graph = graph
        self.heuristic = heuristic_func

    def search(self, start, goal):
        """Finds the shortest path from start to goal using A*."""
        
        # A priority queue storing tuples: (f_score, node)
        open_set = [(self.heuristic(start, goal), start)]
        
        # came_from[n] is the node immediately preceding n on the cheapest path
        came_from = {}
        
        # g_score[n] is the cost of the cheapest path from start to n
        g_score = {node: float('inf') for node in self.graph}
        g_score[start] = 0
        
        while open_set:
            # Get the node in the open set with the lowest f_score
            current_f_score, current_node = heapq.heappop(open_set)
            
            # If we reached the goal, reconstruct and return the path
            if current_node == goal:
                path = self.reconstruct_path(came_from, current_node)
                total_cost = g_score[goal]
                return path, total_cost
            
            # Explore neighbors
            for neighbor, distance in self.graph[current_node].items():
                # The distance from start to this neighbor through the current node
                tentative_g_score = g_score[current_node] + distance
                
                # If this path to neighbor is better than any previous one
                if tentative_g_score < g_score[neighbor]:
                    # This path is the new best, record it
                    came_from[neighbor] = current_node
                    g_score[neighbor] = tentative_g_score
                    
                    # Calculate the f_score for this neighbor
                    h_score = self.heuristic(neighbor, goal)
                    f_score = tentative_g_score + h_score
                    
                    # Add to priority queue
                    heapq.heappush(open_set, (f_score, neighbor))
                    
        # If the loop finishes, no path was found
        return None, 0

    def reconstruct_path(self, came_from, current_node):
        """Reconstructs the path from the came_from dictionary."""
        path = [current_node]
        while current_node in came_from:
            current_node = came_from[current_node]
            path.append(current_node)
        return path[::-1] # Reverse to get path from start to end
