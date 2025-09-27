from __future__ import division
from __future__ import print_function

import sys
import math
import time
import queue as Q
import resource 
from collections import deque
import heapq

# Global variables used by writeOutput()
goal_state = None
nodes_expanded = 0
max_depth = 0
start_time = 0


#### SKELETON CODE ####
## The Class that Represents the Puzzle
class PuzzleState(object):
    """
        The PuzzleState stores a board configuration and implements
        movement instructions to generate valid children.
    """
    def __init__(self, config, n, parent=None, action="Initial", cost=0):
        """
        :param config->List : Represents the n*n board, for e.g. [0,1,2,3,4,5,6,7,8] represents the goal state.
        :param n->int : Size of the board
        :param parent->PuzzleState
        :param action->string
        :param cost->int
        """
        if n*n != len(config) or n < 2:
            raise Exception("The length of config is not correct!")
        if set(config) != set(range(n*n)):
            raise Exception("Config contains invalid/duplicate entries : ", config)

        self.n        = n
        self.cost     = cost
        self.parent   = parent
        self.action   = action
        self.config   = config
        self.children = []

        # Get the index and (row, col) of empty block
        self.blank_index = self.config.index(0)

    def display(self):
        """ Display this Puzzle state as a n*n board """
        for i in range(self.n):
            print(self.config[3*i : 3*(i+1)])

    def move_up(self):
        """ 
        Moves the blank tile one row up.
        :return a PuzzleState with the new configuration
        """
        """Move the blank tile one row up"""
        # Find the row index of the blank tile
        row = self.blank_index // self.n
        col = self.blank_index % self.n

        # If we are already on the first row, cannot move up
        if row == 0:
            return None

        # Otherwise swap blank tile with the tile above
        new_config = list(self.config)  # make a copy
        new_blank_index = self.blank_index - self.n
        new_config[self.blank_index], new_config[new_blank_index] = \
            new_config[new_blank_index], new_config[self.blank_index]

        # Create and return new PuzzleState
        return PuzzleState(new_config, self.n, parent=self, action="Up", cost=self.cost + 1)

      
    def move_down(self):
        """
        Moves the blank tile one row down.
        :return a PuzzleState with the new configuration
        """
        """Move the blank tile one row down"""
        row = self.blank_index // self.n
        col = self.blank_index % self.n

        # If we are already on the last row, cannot move down
        if row == self.n - 1:
            return None

        new_config = list(self.config)
        new_blank_index = self.blank_index + self.n
        new_config[self.blank_index], new_config[new_blank_index] = \
            new_config[new_blank_index], new_config[self.blank_index]

        return PuzzleState(new_config, self.n, parent=self, action="Down", cost=self.cost + 1)

      
    def move_left(self):
        """
        Moves the blank tile one column to the left.
        :return a PuzzleState with the new configuration
        """
        row = self.blank_index // self.n
        col = self.blank_index % self.n

        # If we are already in the first column, cannot move left
        if col == 0:
            return None

        new_config = list(self.config)
        new_blank_index = self.blank_index - 1
        new_config[self.blank_index], new_config[new_blank_index] = \
            new_config[new_blank_index], new_config[self.blank_index]

        return PuzzleState(new_config, self.n, parent=self, action="Left", cost=self.cost + 1)


    def move_right(self):
        """
        Moves the blank tile one column to the right.
        :return a PuzzleState with the new configuration
        """
        """Move the blank tile one column to the right"""
        row = self.blank_index // self.n
        col = self.blank_index % self.n

        # If we are already in the last column, cannot move right
        if col == self.n - 1:
            return None

        new_config = list(self.config)
        new_blank_index = self.blank_index + 1
        new_config[self.blank_index], new_config[new_blank_index] = \
            new_config[new_blank_index], new_config[self.blank_index]

        return PuzzleState(new_config, self.n, parent=self, action="Right", cost=self.cost + 1)
      
    def expand(self):
        """ Generate the child nodes of this node """
        
        # Node has already been expanded
        if len(self.children) != 0:
            return self.children
        
        # Add child nodes in order of UDLR
        children = [
            self.move_up(),
            self.move_down(),
            self.move_left(),
            self.move_right()]

        # Compose self.children of all non-None children states
        self.children = [state for state in children if state is not None]
        return self.children

# Function that Writes to output.txt

### Students need to change the method to have the corresponding parameters
def writeOutput():
    """Write the required output stats to output.txt"""
    global goal_state, nodes_expanded, max_depth, start_time
    path = []
    state = goal_state
    while state.parent is not None:
        path.append(state.action)
        state = state.parent
    path.reverse()
    cost_of_path = len(path)
    search_depth = goal_state.cost
    end_time = time.time()
    running_time = end_time - start_time
    ram_usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(2**20)

    with open("output.txt", "w") as f:
        f.write("path to goal: " + str(path) + "\n")
        f.write("cost of path: " + str(cost_of_path) + "\n")
        f.write("nodes expanded: " + str(nodes_expanded) + "\n")
        f.write("search depth: " + str(search_depth) + "\n")
        f.write("max search depth: " + str(max_depth) + "\n")
        f.write("running time: " + format(running_time, ".8f") + "\n")
        f.write("max ram usage: " + format(ram_usage, ".8f") + "\n")


def bfs_search(initial_state):
    """BFS search"""
    global goal_state, nodes_expanded, max_depth, start_time
    start_time = time.time()
    frontier = deque([initial_state])
    explored = {tuple(initial_state.config)}  # mark initial state visited
    nodes_expanded = 0
    max_depth = 0

    while frontier:
        state = frontier.popleft()
        if test_goal(state):
            goal_state = state
            writeOutput()
            return state
        nodes_expanded += 1
        for child in state.expand():
            config_tuple = tuple(child.config)
            if config_tuple not in explored:
                frontier.append(child)
                explored.add(config_tuple)
                max_depth = max(max_depth, child.cost)
    print("No solution found")
    return None



def dfs_search(initial_state):
    global goal_state, nodes_expanded, max_depth, start_time
    start_time = time.time()
    stack = [initial_state]
    explored = set()
    nodes_expanded = 0
    max_depth = 0

    while stack:
        state = stack.pop()
        if test_goal(state):
            goal_state = state
            writeOutput()
            return state

        explored.add(tuple(state.config))
        nodes_expanded += 1

        # push children in reverse UDLR order
        for child in reversed(state.expand()):
            config_tuple = tuple(child.config)
            # check only explored set
            if config_tuple not in explored:
                stack.append(child)
                explored.add(config_tuple)  # mark as visited immediately
                max_depth = max(max_depth, child.cost)

    print("No solution found")
    return None



def A_star_search(initial_state):
    """A * search"""
    global goal_state, nodes_expanded, max_depth, start_time
    start_time = time.time()
    heap = []
    counter = 0  # unique counter to break ties

    # push initial state
    heapq.heappush(heap, (calculate_total_cost(initial_state), counter, initial_state))
    explored = set()
    nodes_expanded = 0
    max_depth = 0

    while heap:
        f, _, state = heapq.heappop(heap)
        if test_goal(state):
            goal_state = state
            writeOutput()
            return state

        explored.add(tuple(state.config))
        nodes_expanded += 1

        for child in state.expand():
            config_tuple = tuple(child.config)
            if config_tuple not in explored:
                counter += 1
                f_child = calculate_total_cost(child)
                heapq.heappush(heap, (f_child, counter, child))
                max_depth = max(max_depth, child.cost)

    print("No solution found")
    return None

def calculate_total_cost(state):
    """calculate the total estimated cost of a state"""
    ### STUDENT CODE GOES HERE ###
    total_distance = 0
    for idx, value in enumerate(state.config):
        total_distance += calculate_manhattan_dist(idx, value, state.n)
    return state.cost + total_distance


def calculate_manhattan_dist(idx, value, n):
    """calculate the manhattan distance of a tile"""
    ### STUDENT CODE GOES HERE ###
    # Skip blank tile
    if value == 0:
        return 0

    current_row = idx // n
    current_col = idx % n
    goal_row = value // n
    goal_col = value % n

    return abs(current_row - goal_row) + abs(current_col - goal_col)

def test_goal(puzzle_state):
    """test the state is the goal state or not"""
    ### STUDENT CODE GOES HERE ###
    goal = list(range(puzzle_state.n * puzzle_state.n))
    return puzzle_state.config == goal

# Main Function that reads in Input and Runs corresponding Algorithm
def main():
    search_mode = sys.argv[1].lower()
    begin_state = sys.argv[2].split(",")
    begin_state = list(map(int, begin_state))
    board_size  = int(math.sqrt(len(begin_state)))
    hard_state  = PuzzleState(begin_state, board_size)
    start_time  = time.time()
    
    if   search_mode == "bfs": bfs_search(hard_state)
    elif search_mode == "dfs": dfs_search(hard_state)
    elif search_mode == "ast": A_star_search(hard_state)
    else: 
        print("Enter valid command arguments !")
        
    end_time = time.time()
    print("Program completed in %.3f second(s)"%(end_time-start_time))

if __name__ == '__main__':
    main()
