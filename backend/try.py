from sympy import symbols

# Input: Number of symbols
n = int(input("Enter the number of symbols (n): "))

# Dynamically create an array of symbols p1, p2, ..., pn
symbols_array = symbols(f'p1:{n+1}')

# Display the symbols array
print("Symbols array:", symbols_array)
