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

def get_puzzle():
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



def run_file_input():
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
               print("Each line must contain exactly n entries.")
               sys.exit()

            row = [int(x) for x in line]
            givens = [x for x in row if x != -1]

            if len(givens) != len(set(givens)):
              print("Error: Repeated given in a row were detected.")
              sys.exit()

            for x in row:
              if x != -1 and (x < 0 or x >= n):
                print("Givens were outside the range.")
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

    print("Random solution for", n, "x", n, "Latin Square:")
    solution = randomSolution(puzzle, n)
    printSquare(solution)
    initial_cost = cost(solution, n)
    print("Cost:", initial_cost)

    initial_solution = [row.copy() for row in solution] # So that results for this task are not used for later

    # Local search
    iteration = int(input("Iteration Limit: "))
    cost_history = [cost(solution, n)]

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
        print("Required iterations for success: ", len(cost_history) - 1)
    else:
        print("Final cost: ", cost(solution, n))
        print("Total iterations used: ", len(cost_history) - 1)

    plt.plot(range(len(cost_history)), cost_history, label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost", fontsize = 20)
    plt.legend()
    plt.show()



    ## Program 2a: Optimised Local Search
    # Main Program 2a: Ask the user to specify the input file.

    print("\033[1mNow we will solve the same partial latin square problem, and see if the new approach, cost guided is more effient.\033[0m")
    solution = [row.copy() for row in initial_solution]

    # Local search 2
    # The following allows for it to be more user friendly, allowing them to change iteration limit if they want, and also allows for a break between the 2 graphs printing
    answer = input("Would you like to keep the same iteration limit? Y/N    ").upper()
    if answer == "Y":
      iteration = iteration
    elif answer == "N":
        iteration = int(input("Iteration Limit for Task 2: "))
    else:
        iteration = int(input("Invalid Input, desired Iteration Limit for task 2: "))
    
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

        a = random.choice([j for j in position if j in swappable_columns]) # Makes sure the first value considered for a swap is from a column with a cost
        b = random.choice([j for j in position if j != a])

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

    plt.plot(range(len(cost_history_2)), cost_history_2, label = f"Initial Cost = {initial_cost}, Final Cost = {cost(solution, n)}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost", fontsize = 20)
    plt.legend()
    plt.show()



## Program 2b: using API input
# Main Program 1: Uses input from sudoku website.
def run_api_input():
    print("\033[1mThe following will solve an imported partial latin square problem, using a descent algorithm with random swaps.\033[0m")

    # Main Program: Load the puzzle directly from the web API
    puzzle, n, numberOfGivens = get_puzzle()

    # prints root solution if no givens
    if numberOfGivens == 0:
        root_solution = root(n)
        print("Zero entries given, root solution for", n, "x", n, "Latin Square:")
        printSquare(root_solution)
        print("Cost: 0")
        sys.exit()
    # Prints random solution if givens are present

    print("Random solution for", n, "x", n, "Latin Square:")
    solution = randomSolution(puzzle, n)
    printSquare(solution)
    initial_cost = cost(solution, n)
    print("Cost:", initial_cost)

    initial_solution = [row.copy() for row in solution] # So that results for this task are not used for later

    # Local search
    print("Each iteration attempts to improve the puzzle by swapping two unfixed numbers in a row, set a limit incase it gets stuck.")
    iteration = int(input("Iteration Limit for task 2b (both approachs): "))
    cost_history_3 = [cost(solution, n)]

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
        cost_history_3.append(cost(solution, n))

        if old_cost == 0:
            break
        
    printSquare(solution)

    if cost(solution, n) == 0:
        print("Final cost was 0, program was successful.")
        print("Required iterations for success: ", len(cost_history_3) - 1)
    else:
        print("Final cost: ", cost(solution, n))
        print("Total iterations used: ", len(cost_history_3) - 1)



    # Main Program 2: Uses input from sudoku website, with optimised local search.

    print("\033[1mNow we will solve the same imported partial latin square problem with cost guided search, to see if it's more efficient.\033[0m")
    solution = [row.copy() for row in initial_solution]

    # Local search 2
    # The following allows for it to be more user friendly, allowing them to change iteration limit if they want, and also allows for a break between the 2 graphs printing

    cost_history_4 = [cost(solution, n)]
    old_cost = cost_history_4[0]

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

        a = random.choice([j for j in position if j in swappable_columns]) # Makes sure the first value considered for a swap is from a column with a cost
        b = random.choice([j for j in position if j != a])

        solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]
        new_cost = cost(solution, n)

        if new_cost <= old_cost:
            old_cost = new_cost
        else:
            solution[row_number][a], solution[row_number][b] = solution[row_number][b], solution[row_number][a]

        cost_history_4.append(old_cost)

        if old_cost == 0:
            break
        
    printSquare(solution)

    if cost(solution, n) == 0:
        print("Final cost was 0, program was successful.")
        print("Required iterations for success: ", len(cost_history_4) - 1)
    else:
        print("Final cost: ", cost(solution, n))
        print("Total iterations used: ", len(cost_history_4) - 1)


    plt.plot(range(len(cost_history_3)), cost_history_3, label = f"Initial Cost = {cost_history_3[0]}, Final Cost = {cost_history_3[-1]}")
    plt.plot(range(len(cost_history_4)), cost_history_4, label = f"Initial Cost = {cost_history_4[0]}, Final Cost = {cost_history_4[-1]}")
    plt.xlabel("Iterations", fontsize = 15)
    plt.ylabel("Cost", fontsize = 15)
    plt.title("Iterations vs Cost", fontsize = 20)
    plt.legend()
    plt.grid(True)
    plt.show()

choice = input("Enter F to run the file program, A to run the API program or X to exit: ")

if choice == "F" or choice == "f":
    run_file_input()
elif choice == "A" or choice == "a":
    run_api_input()
elif choice == "X" or choice == "x":
    print("Exiting")
    sys.exit()
else:
    print("Invalid choice. Enter F for file input or A for random puzzle or X to exit")
