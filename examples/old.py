# Dr Michaels
# 12/01/26
# graph_coloring.py
# This file contains an adjacency matrix implementation of an unweighted graph
# It also contains two algorithms for graph coloring, one which uses backtracking,
# and one which uses a greedy approach. The backtracking should find an optimal coloring
# The greedy will find a coloring of at most d+1, where d is the highest degree of any node
# in the input graph.
# We have three test graphs with which to verify our results. 


class Graph:

    def __init__(self, num_nodes):
        self.num_nodes = num_nodes
        self.graph = []
        for i in range(num_nodes):
            self.graph.append([0 for x in range(num_nodes)])
        self.num_edges = 0

    def get_num_nodes(self):
        return self.num_nodes
    
    def get_edge(self, i, j):
        if i > -1 and i < self.num_nodes and j > -1 and j < self.num_nodes:
            return self.graph[i][j]
        else:
            return -1234567890
        
    def get_degree(self, i):
        count = -1
        if i < self.num_nodes and i > -1:
            count = 0
            for val in self.graph[i]:
                if val > 0:
                    count += 1
        return count
        
    def add_undirected_edge(self, i, j):
        if i > -1 and i < self.num_nodes and j > -1 and j < self.num_nodes:
            if self.graph[i][j] == 0:
                self.graph[i][j] = 1
                self.graph[j][i] = 1
                self.num_edges += 2
            else:
                self.graph[i][j] = 1
                self.graph[j][i] = 1

    def add_directed_edge(self, i, j):
        if i > -1 and i < self.num_nodes and j > -1 and j < self.num_nodes:
            if self.graph[i][j] == 0:
                self.graph[i][j] = 1
                self.num_edges += 1
            else:
                self.graph[i][j] = 1

    def __str__(self):
        result = "Num Nodes: %d\nNum Edges: %d\n" % (self.num_nodes, self.num_edges)
        for i in range(self.num_nodes):
            result += "Node %d: " % i
            for j in range(self.num_nodes):
                if self.graph[i][j] > 0:
                    result += "<%d, %d> " % (i, j)
            result += "\n"
        return result

# A greedy graph coloring algorithm
# Iterates across the nodes, continually updating a color array
# and an array noting if a node can be colored
def greedy_color(my_graph):
    num_nodes = my_graph.get_num_nodes()
    # Will store coloring of graph nodes
    result = [-1 for _ in range(num_nodes)] # Marks as being uncolored
    if num_nodes == 0:
        return result
    result[0] = 0 # Mark node 0 initially as color 0
    # available[c] is True while some already-colored neighbor of u uses color c,
    # i.e. True means color c is NOT available for u. Recall at most we have num_nodes colors if graph is complete
    available = [False for _ in range(num_nodes)]

    for u in range(1,num_nodes):
        
        for i in range(num_nodes):
            # Determine if colors are available
            if my_graph.get_edge(u,i) > 0:
                if result[i] != -1:
                    available[result[i]] = True
        color = 0
        while color < num_nodes:
            if (available[color] == False):
                break
            color += 1
        result[u] = color

        for i in range(num_nodes):
            # Determine if colors are available
            if my_graph.get_edge(u,i) > 0:
                if result[i] != -1:
                    available[result[i]] = False
        # print(result)

    return result
        

# Brute force backtracking approach
# Tries to fit a chromatic number to the input graph
# Note: this numbers its colors from 1, while the greedy methods number from 0
def graph_color(my_graph):
    num_nodes = my_graph.get_num_nodes()
    color = [0 for _ in range(num_nodes)]

    for num_colors in range(1, num_nodes+1):
        # Tries to fit a chromatic number of size 1, 2, 3, ....
        if graph_color_helper(my_graph, color, num_colors, 0):
            break

    return color

# Helper function for the backtracking problem.
def graph_color_helper(my_graph, color, num_colors, node):
    num_nodes = my_graph.get_num_nodes()
    if node == num_nodes:
        return True
    
    # Tries to color all nodes with num_colors # of colors
    for c in range(1, num_colors+1):
        # If we can color node with c, do so and go further
        # If it does this path does not mark a node as colored, unmark and proceed to a higher color
        if safe_to_color(node, my_graph, color, c):
            color[node] = c

            if graph_color_helper(my_graph, color, num_colors, node+1):
                return True
            
            color[node] = 0

    return False

# Checks to see if color is found in the adjacencies of input node
def safe_to_color(node, my_graph, color_array, color):
    for i in range(my_graph.get_num_nodes()):
        if my_graph.get_edge(node, i) and color == color_array[i]:
            return False
    return True


# Counts how many different colors a coloring uses
def count_colors(result):
    return len(set(result))

# Checks that every node is colored and no edge joins two nodes of the same color
def is_valid_coloring(my_graph, result):
    num_nodes = my_graph.get_num_nodes()
    for u in range(num_nodes):
        if result[u] < 0:
            return False
        for v in range(u + 1, num_nodes):
            if my_graph.get_edge(u, v) > 0 and result[u] == result[v]:
                return False
    return True

# Greedy coloring that visits the nodes in a given order
# Each node takes the smallest color that none of its colored neighbors use
def greedy_color_in_order(my_graph, order):
    num_nodes = my_graph.get_num_nodes()
    result = [-1 for _ in range(num_nodes)]
    for u in order:
        used = [False for _ in range(num_nodes)]
        for i in range(num_nodes):
            if my_graph.get_edge(u, i) > 0 and result[i] != -1:
                used[result[i]] = True
        color = 0
        while used[color]:
            color += 1
        result[u] = color
    return result

# Welsh-Powell: greedy, but the nodes are visited from highest degree to lowest
# The order is fixed once, before any node is colored. Ties keep the lower node number first.
def welsh_powell_color(my_graph):
    num_nodes = my_graph.get_num_nodes()
    order = sorted(range(num_nodes), key=lambda u: -my_graph.get_degree(u))
    return greedy_color_in_order(my_graph, order)

# DSatur (degree of saturation): the order is chosen as we go
# Next we color the uncolored node whose neighbors already use the most DIFFERENT colors
# (the most constrained node), breaking ties by higher degree, then by lower node number
def dsatur_color(my_graph):
    num_nodes = my_graph.get_num_nodes()
    result = [-1 for _ in range(num_nodes)]
    for _ in range(num_nodes):
        best = -1
        best_key = None
        for u in range(num_nodes):
            if result[u] != -1:
                continue
            neighbor_colors = set()
            for i in range(num_nodes):
                if my_graph.get_edge(u, i) > 0 and result[i] != -1:
                    neighbor_colors.add(result[i])
            key = (len(neighbor_colors), my_graph.get_degree(u))
            if best_key is None or key > best_key:
                best, best_key = u, key
        used = [False for _ in range(num_nodes)]
        for i in range(num_nodes):
            if my_graph.get_edge(best, i) > 0 and result[i] != -1:
                used[result[i]] = True
        color = 0
        while used[color]:
            color += 1
        result[best] = color
    return result

# A crown graph: two rows of 4 nodes, a_i (even numbers) and b_i (odd numbers),
# with a_i joined to every b_j except its partner b_i. It is bipartite, so 2 colors suffice,
# but every node has the same degree and visiting nodes in number order makes greedy use 4.
def make_test_four():
    test_four = Graph(8)
    for i in range(4):
        for j in range(4):
            if i != j:
                test_four.add_undirected_edge(2 * i, 2 * j + 1)
    return test_four

# A 4x4 Sudoku as graph coloring. Cells are nodes 0-15 (node 4*row + col),
# joined when they share a row, a column or a 2x2 box. Nodes 16-19 are "digit" nodes
# joined into a K4, so they take four different colors and digit nodes name the colors.
# A clue cell is joined to the 3 digit nodes it is NOT, which forces its color.
def make_sudoku(puzzle):
    g = Graph(20)
    for a in range(16):
        for b in range(a + 1, 16):
            ra, ca, rb, cb = a // 4, a % 4, b // 4, b % 4
            if ra == rb or ca == cb or (ra // 2 == rb // 2 and ca // 2 == cb // 2):
                g.add_undirected_edge(a, b)
    for d1 in range(4):
        for d2 in range(d1 + 1, 4):
            g.add_undirected_edge(16 + d1, 16 + d2)
    for r in range(4):
        for c in range(4):
            if puzzle[r][c]:
                for d in range(4):
                    if d != puzzle[r][c] - 1:
                        g.add_undirected_edge(4 * r + c, 16 + d)
    return g


def print_colors(result):
    print("The coloring of a graph of size %d" % len(result))
    for i in range(len(result)):
        print("Vertex %2d: Color %d" % (i, result[i]))

def make_test_one():
    test_one = Graph(7)
    test_one.add_undirected_edge(0, 1)
    test_one.add_undirected_edge(0, 2)
    test_one.add_undirected_edge(0, 3)
    test_one.add_undirected_edge(1, 3)
    test_one.add_undirected_edge(1, 4)
    test_one.add_undirected_edge(2, 3)
    test_one.add_undirected_edge(2, 5)
    test_one.add_undirected_edge(3, 4)
    test_one.add_undirected_edge(3, 5)
    test_one.add_undirected_edge(3, 6)
    test_one.add_undirected_edge(4, 6)
    test_one.add_undirected_edge(5, 6)
    return test_one


def make_test_two():
    test_two = Graph(10)
    test_two.add_undirected_edge(0, 1)
    test_two.add_undirected_edge(0, 3)
    test_two.add_undirected_edge(0, 4)
    test_two.add_undirected_edge(1, 4)
    test_two.add_undirected_edge(1, 5)
    test_two.add_undirected_edge(1, 2)
    test_two.add_undirected_edge(2, 5)
    test_two.add_undirected_edge(2, 6)
    test_two.add_undirected_edge(3, 4)
    test_two.add_undirected_edge(3, 7)
    test_two.add_undirected_edge(4, 5)
    test_two.add_undirected_edge(4, 7)
    test_two.add_undirected_edge(4, 8)
    test_two.add_undirected_edge(5, 6)
    test_two.add_undirected_edge(5, 8)
    test_two.add_undirected_edge(5, 9)
    test_two.add_undirected_edge(6, 9)
    test_two.add_undirected_edge(7, 8)
    test_two.add_undirected_edge(8, 9)
    return test_two

def make_test_three():
    test_three = Graph(5)
    test_three.add_undirected_edge(0,1)
    test_three.add_undirected_edge(0,2)
    test_three.add_undirected_edge(1,2)
    test_three.add_undirected_edge(1,4)
    test_three.add_undirected_edge(2,4)
    test_three.add_undirected_edge(4,3)
    return test_three



# Turns a coloring of the Sudoku graph back into a grid of digits
def print_sudoku(color):
    digit = {color[16 + d]: d + 1 for d in range(4)}
    for r in range(4):
        print(" ".join(str(digit[color[4 * r + c]]) for c in range(4)))

def compare_methods(graphs):
    print("%-8s %7s %13s %7s %13s" % ("Graph", "Greedy", "Welsh-Powell", "DSatur", "Backtracking"))
    for name, g in graphs:
        counts = []
        for method in (greedy_color, welsh_powell_color, dsatur_color, graph_color):
            result = method(g)
            if not is_valid_coloring(g, [c - 1 for c in result] if method is graph_color else result):
                counts.append("invalid")
            else:
                counts.append(str(count_colors(result)))
        print("%-8s %7s %13s %7s %13s" % (name, counts[0], counts[1], counts[2], counts[3]))

def main():
    print("This will be our test of the graph coloring algorithm!")
    print("We will start with our initial test graph, and then migrate to more complex graphs")
    test_one = make_test_one()
    print(test_one)
    test_two = make_test_two()
    print(test_two)
    test_three = make_test_three()
    print("The degree of node 1 is: %d" % test_one.get_degree(1))
    print("The degree of node 3 is: %d" % test_one.get_degree(3))
    print("The degree of node 7 is: %d" % test_one.get_degree(7)) # Should return -1. If we get negative degree we know there is a mistake

    result = greedy_color(test_one)
    result2 = graph_color(test_one)
    print("WE will now show results from both greedy and backtracking. Greedy will always be presented first")
    print_colors(result)
    print("******************")
    print_colors(result2)
    print("\nNow for graph 2!")
    result = greedy_color(test_two)
    result2 = graph_color(test_two)
    print_colors(result)
    print("******************")
    print_colors(result2)
    print("\nNow for graph 3!")
    result = greedy_color(test_three)
    result2 = graph_color(test_three)
    print_colors(result)
    print("******************")
    print_colors(result2)

    print("\nComparing the methods: number of colors used")
    compare_methods([("Test 1", test_one), ("Test 2", test_two), ("Test 3", test_three), ("Test 4", make_test_four())])

    print("\nA 4x4 Sudoku solved as a graph coloring problem")
    puzzle = [[1, 0, 0, 0],
              [0, 0, 3, 0],
              [0, 4, 0, 0],
              [0, 0, 0, 2]]
    print_sudoku(graph_color(make_sudoku(puzzle)))

main()