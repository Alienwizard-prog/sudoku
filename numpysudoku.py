import os
import numpy as np
import matplotlib.pyplot as plt


def is_safe(grid, row, col, num):
    if num in grid[row, :] or num in grid[:, col]:
        return False
    br, bc = 3 * (row // 3), 3 * (col // 3)
    if num in grid[br:br+3, bc:bc+3]:
        return False
    return True


def solve_sudoku(grid):
    for i in range(9):
        for j in range(9):
            if grid[i, j] == 0:
                for num in range(1, 10):
                    if is_safe(grid, i, j, num):
                        grid[i, j] = num
                        if solve_sudoku(grid):
                            return True
                        grid[i, j] = 0
                return False
    return True


def generate_full_sudoku():
    grid = np.zeros((9, 9), dtype=int)
    def fill(cell=0):
        if cell == 81:
            return True
        r, c = divmod(cell, 9)
        if grid[r, c] != 0:
            return fill(cell + 1)
        nums = list(range(1, 10))
        np.random.shuffle(nums)
        for num in nums:
            if is_safe(grid, r, c, num):
                grid[r, c] = num
                if fill(cell + 1):
                    return True
                grid[r, c] = 0
        return False
    fill()
    return grid


def unique_solution_count(grid, limit=2):
    count = 0
    def backtrack(cell=0):
        nonlocal count
        if count >= limit:
            return
        if cell == 81:
            count += 1
            return
        r, c = divmod(cell, 9)
        if grid[r, c] != 0:
            backtrack(cell + 1)
        else:
            for num in range(1, 10):
                if is_safe(grid, r, c, num):
                    grid[r, c] = num
                    backtrack(cell + 1)
                    grid[r, c] = 0
    backtrack()
    return count


def generate_puzzle(solution, removals=40):
    puzzle = solution.copy()
    cells = np.random.permutation(81)
    removed = 0
    for cell in cells:
        if removed >= removals:
            break
        r, c = divmod(cell, 9)
        backup = puzzle[r, c]
        puzzle[r, c] = 0
        if unique_solution_count(puzzle.copy()) != 1:
            puzzle[r, c] = backup
        else:
            removed += 1
    return puzzle


def plot_grid(grid, filename):
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.set_xticks(np.arange(10) - 0.5)
    ax.set_yticks(np.arange(10) - 0.5)
    for i in range(9):
        for j in range(9):
            if grid[i, j] != 0:
                ax.text(j, i, str(grid[i, j]), va='center', ha='center', fontsize=16)
    ax.grid(which='major', linewidth=1)
    for x in [3, 6]:
        ax.axhline(x - 0.5, linewidth=2)
        ax.axvline(x - 0.5, linewidth=2)
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()


if __name__ == '__main__':
    # Çalışma dizinini al
    base_dir = os.getcwd()

    # 1) Sudoku bulmacası oluştur
    solution = generate_full_sudoku()
    puzzle = generate_puzzle(solution, removals=40)
    puzzle_path = os.path.join(base_dir, 'sudoku.npy')
    np.save(puzzle_path, puzzle)
    puzzle_img = os.path.join(base_dir, 'sudoku_puzzle.png')
    plot_grid(puzzle, puzzle_img)
    print(f"Sudoku puzzle image saved to: {puzzle_img}")
    print(f"Puzzle array saved to: {puzzle_path}")

    # 2) Kaydedilen dosyayı tekrar yükle ve çöz
    try:
        grid = np.load(puzzle_path)
        if solve_sudoku(grid):
            solution_img = os.path.join(base_dir, 'sudoku_solution.png')
            plot_grid(grid, solution_img)
            print(f"Sudoku solution image saved to: {solution_img}")
        else:
            print("No solution exists for the provided puzzle.")
    except Exception as e:
        print(f"Error loading puzzle file: {e}")
