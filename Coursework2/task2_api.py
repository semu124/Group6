import random
import sys
import matplotlib.pyplot as plt
import requests

def get_puzzle():
    # Fetch the sudoku puzzle from api
    x = requests.get(
        "https://sudoku-api.vercel.app/api/dosuku?query="
        "{newboard(limit:1){grids{value,solution,difficulty},results,message}}"
    )
    result = x.json()

    # A is a list of dictionaries, each dictionary contains the value, solution and difficulty
    A = result["newboard"]["grids"]

    # unsolved_grid grabs the first element of the list
    unsolved_grid = A[0]["value"]

    # make an empty 9x9 grid filled with -1s
    n = 9
    puzzle = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(-1)
        puzzle.append(row)

    # fill puzzle with givens from unsolved_grid
    numberOfGivens = 0
    for i in range(n):
        for j in range(n):
            if unsolved_grid[i][j] != 0:
                puzzle[i][j] = unsolved_grid[i][j] - 1
                numberOfGivens += 1

    print("Web puzzle loaded:")
    for i in range(n):
        print(puzzle[i])

    return puzzle, n, numberOfGivens



def printSquare(X):
    # Prints n x n square row by row
    for i in range(n):
        for j in range(n):
            print(X[i][j], end="\t")
        print(end="\n")
                      
def root(n):
    # Generates root solution for n x n square
    return [[(i+j) % n for j in range(n)] for i in range(n)]

def randomSolution(puzzle, n):
    
    # Generates random solution for n x n square leaving the given entries in place
    solution = []
    for i in range(n):
        used = {item for item in puzzle[i] if item != -1} # Identifies givens in row i
        unused = [item for item in range(n) if item not in used] # Identifies unused numbers in row i
        rand_order = random.sample(unused, len(unused)) # Randomly orders the unused numbers in row i

        solved_row = []
        for j in range(n):
            if puzzle[i][j] != -1:
                solved_row.append(puzzle[i][j]) # Preserves givens in row i
            else:
                solved_row.append(rand_order.pop()) # Fills blanks with randomly ordered unused numbers in row i

        solution.append(solved_row)
    
    return solution

def cost(solution, n):
    
    total_cost = 0
    
    for j in range(n):
        # Create set of values present in column j
        column = {solution[i][j] for i in range(n)} 
        
        # Increases cost for every missing value
        for value in range(n):
            if value not in column:
                total_cost += 1             

    return total_cost
def columnCost(solution, n, j):
    # Counts the missing values in column j
    column = {solution[i][j] for i in range(n)}
    return n - len(column)

def costlyColumns(solution, n):
    # Identifies the columns that have a cost
    return [j for j in range(n) if columnCost(solution, n, j) > 0]

# Main Program: Load the puzzle directly from the web API
puzzle, n, numberOfGivens = get_puzzle()
# Prints root solution if no givens
if numberOfGivens == 0:
    root_solution = root(n)
    print("Zero entries given. Root solution for", n, "x", n, "Latin Square:")
    printSquare(root_solution)
    print("Cost: 0")
    sys.exit()   # Halts program for zero given entries

# Prints random solution if givens are present

print("Random solution for", n, "x", n, "Latin Square:")
solution = randomSolution(puzzle, n)
printSquare(solution)
initial_cost = cost(solution, n)
print("Cost:", initial_cost)


initial_solution = [row.copy() for row in solution] # so that results for this task are not used for later

# Local search
iteration = int(input("Iteration Limit for local search: "))
cost_history = [cost(solution, n)]

for i in range(iteration):
    avaliable_rows = []
    for i in range(n):
        if puzzle[i].count(-1) >= 2:
            avaliable_rows.append(i)

    if len(avaliable_rows) == 0:
            break
    
    row_number = random.choice(avaliable_rows)

    position = []
    for j in range(n):
        if puzzle[row_number][j] == -1:
            position.append(j)

    old_cost = cost(solution, n)

    if len(position) >= 2:
        a, b = random.sample(position, 2)
        # swap the two numbers selected 
        solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]
        new_cost = cost(solution, n)
        # check if the cost has been improved
        if new_cost <= old_cost:
            old_cost = new_cost
        else:
            solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]
    cost_history.append(cost(solution, n))

    if old_cost == 0:
        break
    
printSquare(solution)

if cost(solution, n) == 0:
    print("Cost history: ", cost_history)
    print("Final cost was 0, program was successful")
    print("Required iterations for success: ", len(cost_history) - 1)
else:
    print("Cost history: ", cost_history)
    print("Final cost: ", cost(solution, n))
    print("Total iterations used: ", len(cost_history) - 1)

plt.plot(range(len(cost_history)), cost_history)
plt.xlabel("Number of random swaps")
plt.ylabel("Cost")
plt.title("Cost over time")
plt.show()


# task 2?
solution = [row.copy() for row in initial_solution] # task 2 wll have its own results/ does not inherate from task 1

iteration = int(input("Iteration Limit two: "))
cost_history_2 = [cost(solution, n)]
old_cost = cost_history_2[0]

for i in range(iteration):

    swappable_columns = costlyColumns(solution, n) # Identifies the columns that currently have a cost

    avaliable_rows = []
    for r in range(n):
        position = [j for j in range(n) if puzzle[r][j] == -1]
        if len(position) >= 2 and any(j in swappable_columns for j in position):
            avaliable_rows.append(r)

    if len(avaliable_rows) == 0:
        break

    row_number = random.choice(avaliable_rows)
    position = [j for j in range(n) if puzzle[row_number][j] == -1]

    a = random.choice([j for j in position if j in swappable_columns])
    b = random.choice([j for j in position if j !=a])

    solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]
    new_cost = cost(solution, n)

    if new_cost <= old_cost:
        old_cost = new_cost
    else:
        solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]

    cost_history_2.append(old_cost)

    if old_cost == 0:
        break
    
printSquare(solution)

if cost(solution, n) == 0:
    print("Final cost was 0, program was successful.")
    print("Required iterations for success: ", len(cost_history_2) - 1)
else:
    print("Final cost: ", cost(solution, n))
    print("Total iterations used: ", len(cost_history_2) - 1)
    print("cost history: ", cost_history_2)

plt.plot(range(len(cost_history_2)), cost_history_2, label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
plt.axvline(x = len(cost_history_2), color = "black", linestyle = "--")
plt.xlabel("Number of random swaps", fontsize = 15)
plt.ylabel("Cost", fontsize = 15)
plt.title("Cost over time", fontsize = 20)
plt.legend()
plt.show()

## comparison 
print("The average accross different methods:", "local search in task 1 had average of ", sum(cost_history) / len(cost_history), " and task 2 part one had an average of", sum(cost_history_2) / len(cost_history_2))
