import random

def printSquare(X):
    #Prints the contents of a Latin square to the screen in a neat way
    for i in range(n):
        for j in range(n):
            print(X[i][j], end="\t")
        print(end="\n")
                      
def root(n):
    return [[(i+j) % n for j in range(n)] for i in range(n)]

def randomSolution(puzzle, n):
    solution = []
    for i in range(n):
        used = {item for item in puzzle[i] if item != -1}
        unused = [item for item in range(n) if item not in used]
        rand_order = random.sample(unused, len(unused))

        solved_row = []
        for j in range(n):
            if puzzle[i][j] != -1:
                solved_row.append(puzzle[i][j])
            else:
                solved_row.append(rand_order.pop())

        solution.append(solved_row)
    return solution

# Main Program: Ask the user to specify the input file.
filename = input("Enter problem file name >> ")

# Now read the input file line by line
numberOfGivens = 0
n = 0

with open(filename, "r") as f:
    # Read the first line of the file to get the value for n
    line = f.readline().split()
    n = int(line[0])
    # Now define the n x n array to hold the puzzle and read the rest of the file
    puzzle = [[-1 for j in range(n)] for i in range(n)]
    for i in range(n):
        line = f.readline().split()
        for j in range(n):
            puzzle[i][j] = int(line[j])
            if puzzle[i][j] != -1:
                numberOfGivens += 1

        
            
print(filename, "has been read in correctly.")

if numberOfGivens == 0:
    root = root(n)
    print("Zero entries given. Root solution for", n, "x", n, "Latin Square:")
    printSquare(root)
else:
    print("Random solution for", n, "x", n, "Latin Square:")
    solution = randomSolution(puzzle, n)
    printSquare(solution)
