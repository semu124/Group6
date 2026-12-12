import random
import sys
import matplotlib.pyplot as plt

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



# Main Program 1: Ask the user to specify the input file.

print("\033[1mFirst we will solve a partial latin square problem with random swaps.\033[0m")
filename = input("Enter problem file name >> ") # Prompts user for problem file name

numberOfGivens = 0
n = 0

with open(filename, "r") as f:
    # Read the first line of the file to get dimension n of the square
    line = f.readline().split()
    n = int(line[0])
    # Define the n x n array of -1 to hold the puzzle and read the rest of the file
    puzzle = [[-1 for j in range(n)] for i in range(n)]
    for i in range(n):
        line = f.readline().split()
        for j in range(n):
            puzzle[i][j] = int(line[j])
            if puzzle[i][j] != -1:
                numberOfGivens += 1
           
print(filename, "has been read in correctly.")

# Prints root solution if no givens
if numberOfGivens == 0:
    root = root(n)
    print("Zero entries given. Root solution for", n, "x", n, "Latin Square:")
    printSquare(root)
    print("Cost: 0")
    sys.exit()   # Halts program for zero given entries

# Prints random solution if givens are present

print("Random solution for", n, "x", n, "Latin Square:")
solution = randomSolution(puzzle, n)
printSquare(solution)
initial_cost = cost(solution, n)
print("Cost:", initial_cost)

if initial_cost == 0:
    sys.exit()  # Halts program if randomly generated solution is correct.

# Local search
iteration = int(input("Iteration Limit: "))
cost_history = [cost(solution, n)]

for i in range(iteration - 1):
    avaliable_rows = []
    for i in range(n):
        if puzzle[i].count(-1) >= 2:
            avaliable_rows.append(i)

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
    print("Final cost was 0, program was successful.")
    print("Required iterations for success: ", len(cost_history))
else:
    print("Final cost: ", cost(solution, n))
    print("Total iterations used: ", len(cost_history))

plt.plot(range(1, len(cost_history) + 1), cost_history, label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
plt.axvline(x = len(cost_history), color = "black", linestyle = "--", label = f"Iterations used = {len(cost_history)}")
plt.xlabel("Number of random swaps", fontsize = 15)
plt.ylabel("Cost", fontsize = 15)
plt.title("Cost over time", fontsize = 20)
plt.legend()
plt.show()



# Main Program 2: Ask the user to specify the input file.

print("\033[1mNow we will solve a partial latin square problem with a more efficient local search\033[0m")
filename = input("Enter problem file name >> ") # Prompts user for problem file name

numberOfGivens = 0
n = 0

with open(filename, "r") as f:
    # Read the first line of the file to get dimension n of the square
    line = f.readline().split()
    n = int(line[0])
    # Define the n x n array of -1 to hold the puzzle and read the rest of the file
    puzzle = [[-1 for j in range(n)] for i in range(n)]
    for i in range(n):
        line = f.readline().split()
        for j in range(n):
            puzzle[i][j] = int(line[j])
            if puzzle[i][j] != -1:
                numberOfGivens += 1
           
print(filename, "has been read in correctly.")

# Prints root solution if no givens
if numberOfGivens == 0:
    root = root(n)
    print("Zero entries given. Root solution for", n, "x", n, "Latin Square:")
    printSquare(root)
    print("Cost: 0")
    sys.exit()   # Halts program for zero given entries

# Prints random solution if givens are present

print("Random solution for", n, "x", n, "Latin Square:")
solution = randomSolution(puzzle, n)
printSquare(solution)
initial_cost = cost(solution, n)
print("Cost:", initial_cost)

if initial_cost == 0:
    sys.exit()  # Halts program if randomly generated solution is correct.

# Local search
iteration = int(input("Iteration Limit: "))
cost_history = [cost(solution, n)]
old_cost = cost_history[0]

for i in range(iteration - 1):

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

    cost_history.append(old_cost)

    if old_cost == 0:
        break
    
printSquare(solution)

if cost(solution, n) == 0:
    print("Final cost was 0, program was successful.")
    print("Required iterations for success: ", len(cost_history))
else:
    print("Final cost: ", cost(solution, n))
    print("Total iterations used: ", len(cost_history))

plt.plot(range(1, len(cost_history) + 1), cost_history, label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
plt.axvline(x = len(cost_history), color = "black", linestyle = "--", label = f"Iterations used = {len(cost_history)}")
plt.xlabel("Number of random swaps", fontsize = 15)
plt.ylabel("Cost", fontsize = 15)
plt.title("Cost over time", fontsize = 20)
plt.legend()
plt.show()
