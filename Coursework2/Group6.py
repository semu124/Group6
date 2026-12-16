import random
import sys
import matplotlib.pyplot as plt
import requests

def printSquare(X):
    # Prints a matrix with every column lined up, whatever the digit counts
    cells = [["." if x == -1 else str(x) for x in row] for row in X]
    width = max(len(c) for row in cells for c in row)
    for row in cells:
        print("  ".join(c.rjust(width) for c in row))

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

def getPuzzle():
    # Fetch the sudoku puzzle from api
    x = requests.get(
        "https://sudoku-api.vercel.app/api/dosuku?query="
        "{newboard(limit:1){grids{value,solution,difficulty},results,message}}", timeout=10
    )
    x.raise_for_status()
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

    print("Input from https://sudoku-api.vercel.app/api/dosuku?query=")
    printSquare(puzzle)

    return puzzle, n, numberOfGivens

def runFileInput():
    # Main Program 1: Ask the user to specify the input file.
    
    print("\033[1mFirst we will solve a partial latin square problem, using a descent algorithm with random swaps.\033[0m")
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
            if len(line) != n:
               print("\033[1mError: Each line must contain exactly n entries.\033[0m")
               sys.exit()

            row = [int(x) for x in line]
            givens = [x for x in row if x != -1]

            if len(givens) != len(set(givens)):
              print("\033[1mError: Repeated given in a row were detected.\033[0m")
              sys.exit()

            for x in row:
              if x != -1 and (x < 0 or x >= n):
                print("\033[1mError: Givens were outside the range.\033[0m")
                sys.exit()

            puzzle[i]= row
            numberOfGivens += len(givens)   

        for j in range(n):
            column = [puzzle[i][j] for i in range(n)] 
            givens = [x for x in column if x != -1]

            if len(givens) != len(set(givens)):
                print("Repeated given in column detected.")
                sys.exit()   
           
    print(filename, "has been read in correctly.")

    # Prints root solution if no givens
    if numberOfGivens == 0:
       root_solution = root(n)
       print("Zero entries given. Root solution for", n, "x", n, "Latin Square:")
       printSquare(root_solution)
       print("Cost: 0")
       sys.exit()   # Halts program for zero given entries

    # Prints random solution if givens are present
    print("Number of given entries: ", numberOfGivens)
    print("Random solution for", n, "x", n, "Latin Square:")
    solution = randomSolution(puzzle, n)
    printSquare(solution)
    initial_cost = cost(solution, n)
    print("Cost:", initial_cost)

    initial_solution = [row.copy() for row in solution] # So that results for this task are not used for later

    # Local search
    iteration = int(input("Iteration Limit: "))
    cost_history = [cost(solution, n)]
    old_cost = cost_history[0]

    for i in range(iteration):
        available_rows = []

        for i in range(n):
            if puzzle[i].count(-1) >= 2:
                available_rows.append(i)

        if len(available_rows) == 0:
            break

        row_number = random.choice(available_rows)

        position = []
        for j in range(n):
           if puzzle[row_number][j] == -1:
               position.append(j)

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
        print("Required iterations for success: ", len(cost_history) - 1)
    else:
        print("Final cost: ", cost(solution, n))
        print("Total iterations used: ", len(cost_history) - 1)

    plt.plot(range(len(cost_history)), cost_history, color = "red", label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost, using random swaps", fontsize = 18)
    plt.legend()
    plt.xticks(range(0, len(cost_history) + 1, max(1, len(cost_history) // 10)))
    plt.yticks(range(0, max(cost_history) + 1, max(1, max(cost_history) // 10)))
    plt.grid(True, alpha = 0.3)
    plt.show()

    ## Program 2a: Optimised Local Search
    # Main Program 2a: Ask the user to specify the input file.

    print("\033[1mNow we will solve the same partial latin square problem, with a cost-guided local search, to see if this approach is more efficient.\033[0m")
    solution1 = [row.copy() for row in initial_solution]

    # Local search 2
    cost_history_1 = [cost(solution1, n)]
    old_cost = cost_history_1[0]

    for i in range(iteration):

        swappable_columns = costlyColumns(solution1, n) # Identifies the columns that currently have a cost

        avaliable_rows = []
        for r in range(n):
            position = [j for j in range(n) if puzzle[r][j] == -1]
            if len(position) >= 2 and any(j in swappable_columns for j in position):
                avaliable_rows.append(r)

        if len(avaliable_rows) == 0:
           break

        row_number = random.choice(avaliable_rows)
        position = [j for j in range(n) if puzzle[row_number][j] == -1]

        a = random.choice([j for j in position if j in swappable_columns]) # Makes sure the first value considered for a swap is from a column with a cost
        b = random.choice([j for j in position if j != a])

        solution1[row_number][a], solution1[row_number][b] = solution1[row_number][b], solution1[row_number][a]
        new_cost = cost(solution1, n)

        if new_cost <= old_cost:
            old_cost = new_cost
        else:
            solution1[row_number][a], solution1[row_number][b] = solution1[row_number][b], solution1[row_number][a]

        cost_history_1.append(old_cost)

        if old_cost == 0:
            break
            
    printSquare(solution1)

    if cost(solution1, n) == 0:
        print("Final cost was 0, program was successful.")
        print("Required iterations for success: ", len(cost_history_1) - 1)
    else:
        print("Final cost: ", cost(solution1, n))
        print("Total iterations used: ", len(cost_history_1) - 1)

    x_step = max(1, max(len(cost_history), len(cost_history_1)) // 10)
    y_step = max(1, max(max(cost_history), max(cost_history_1)) // 10)

    plt.plot(range(len(cost_history)), cost_history, color = "red", label = f"Random swaps, Final Cost = {cost(solution, n)}")
    plt.plot(range(len(cost_history_1)), cost_history_1, color = "black", label = f"Cost-guided local search, Final Cost = {cost(solution1, n)}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost, comparing previous two methods", fontsize = 14)
    plt.xticks(range(0, max(len(cost_history), len(cost_history_1)) + 1, x_step))
    plt.yticks(range(0, max(max(cost_history), max(cost_history_1)) + 1, y_step))
    plt.grid(True, alpha = 0.3)
    plt.legend()
    plt.show()    

def runAPIinput():
    print("The following will solve an imported partial latin square problem, using both a descent algorithm with random swaps and the cost-guided local search.")

    # Main Program: Load the puzzle directly from the web API
    puzzle, n, numberOfGivens = getPuzzle()

    # prints root solution if no givens
    if numberOfGivens == 0:
        root_solution = root(n)
        print("Zero entries given, root solution for", n, "x", n, "Latin Square:")
        printSquare(root_solution)
        print("Cost: 0")
        sys.exit()
    # Prints random solution if givens are present
    print("Number of given entries: ", numberOfGivens)
    print("Random solution for", n, "x", n, "Latin Square:")
    solution_a = randomSolution(puzzle, n)
    printSquare(solution_a)
    initial_cost = cost(solution_a, n)
    print("Cost:", initial_cost)

    initial_solution2 = [row.copy() for row in solution_a] # So that results for this task are not used for later

    # Local search
    print("\033[1mEach iteration attempts to improve the puzzle by swapping two unfixed numbers in a row, set a limit incase it gets stuck.\033[0m")
    iteration = int(input("Iteration Limit: "))
    cost_history2a = [cost(solution_a, n)]
    old_cost = cost_history2a[0]

    for i in range(iteration):
        available_rows = []

        for i in range(n):
            if puzzle[i].count(-1) >= 2:
                available_rows.append(i)

        if len(available_rows) == 0:
            break

        row_number = random.choice(available_rows)

        position = []
        for j in range(n):
            if puzzle[row_number][j] == -1:
                position.append(j)

        if len(position) >= 2:
            a, b = random.sample(position, 2)
            # swap the two numbers selected 
            solution_a[row_number][a], solution_a[row_number][b] = solution_a[row_number][b], solution_a[row_number][a]
            new_cost = cost(solution_a, n)
            # check if the cost has been improved
            if new_cost <= old_cost:
                old_cost = new_cost
            else:
                solution_a[row_number][a], solution_a[row_number][b] = solution_a[row_number][b], solution_a[row_number][a]
        cost_history2a.append(cost(solution_a, n))

        if old_cost == 0:
            break

    # Main Program 2: Uses input from sudoku website, with optimised local search.
    solution_b = [row.copy() for row in initial_solution2]

    # Local search 2
    cost_history2b = [cost(solution_b, n)]
    old_cost = cost_history2b[0]

    for i in range(iteration):

        swappable_columns = costlyColumns(solution_b, n) # Identifies the columns that currently have a cost

        avaliable_rows = []
        for r in range(n):
            position = [j for j in range(n) if puzzle[r][j] == -1]
            if len(position) >= 2 and any(j in swappable_columns for j in position):
                avaliable_rows.append(r)

        if len(avaliable_rows) == 0:
            break

        row_number = random.choice(avaliable_rows)
        position = [j for j in range(n) if puzzle[row_number][j] == -1]

        a = random.choice([j for j in position if j in swappable_columns]) # Makes sure the first value considered for a swap is from a column with a cost
        b = random.choice([j for j in position if j != a])

        solution_b[row_number][a], solution_b[row_number][b] = solution_b[row_number][b], solution_b[row_number][a]
        new_cost = cost(solution_b, n)

        if new_cost <= old_cost:
            old_cost = new_cost
        else:
            solution_b[row_number][a], solution_b[row_number][b] = solution_b[row_number][b], solution_b[row_number][a]

        cost_history2b.append(old_cost)

        if old_cost == 0:
            break

    print("Solution found using random swaps:")
    printSquare(solution_a)

    if cost(solution_a, n) == 0:
        print("Final cost was 0, program was successful.")
        print("Required iterations for success: ", len(cost_history2a) - 1)
    else:
        print("Final cost: ", cost(solution_a, n))
        print("Total iterations used: ", len(cost_history2a) - 1)

    print("Solution found using the cost-guided local search:")
    printSquare(solution_b)

    if cost(solution_b, n) == 0:
        print("Final cost was 0, program was successful.")
        print("Required iterations for success: ", len(cost_history2b) - 1)
    else:
        print("Final cost: ", cost(solution_b, n))
        print("Total iterations used: ", len(cost_history2b) - 1)

    x_step = max(1, max(len(cost_history2a), len(cost_history2b)) // 10)
    y_step = max(1, max(max(cost_history2a), max(cost_history2b)) // 10)

    plt.plot(range(len(cost_history2a)), cost_history2a, color = "blue", label = f"Random Swaps, Final Cost = {cost_history2a[-1]}")
    plt.plot(range(len(cost_history2b)), cost_history2b, color = "orange", label = f"Cost-guided Local Search, Final Cost = {cost_history2b[-1]}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost (for imported Sudoku)", fontsize = 18)
    plt.legend()
    plt.xticks(range(0, max(len(cost_history2a), len(cost_history2b)) + 1, x_step))
    plt.yticks(range(0, max(max(cost_history2a), max(cost_history2b)) + 1, y_step))
    plt.grid(True, alpha = 0.3)
    plt.show()

choice = input("\033[1mEnter F to run the file program, A to run the API program: \033[0m").upper()

if choice == "F":
    runFileInput()
elif choice == "A":
    runAPIinput()
else:
    print("\033[1mInvalid input. Please rerun the program.\033[0m")
