import os
import shutil
from datetime import datetime

def save_input(expr):
    """Save user input to a file with a timestamp."""
    try:
        # Open the input file in append mode to add new entries
        with open('input.txt', 'a') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Get current timestamp
            f.write(f"{timestamp}: {expr}\n")  # Write the timestamp and expression to the file
    except IOError:
        print("Error: Can't write to file.")  # Handle file write errors

def backup_file():
    """Create a backup of the input file."""
    # Check if the input file exists before attempting to back it up
    if os.path.exists('input.txt'):
        try:
            shutil.copy('input.txt', 'input_backup.txt')  # Copy the input file to a backup file
        except IOError:
            print("Error: Backup failed.")  # Handle backup errors
    else:
        print("No file to backup.")  # Notify if there is no file to back up

def precedence(op):
    """Define precedence for logical operators."""
    # Assign precedence values to logical operators for evaluation order
    if op == 'not':
        return 3
    if op == '^':  # AND
        return 2
    if op == 'v':  # OR
        return 1
    if op in ['->', '<->']:  # IMPLIES and EQUIVALENT
        return 0
    return -1  # Return -1 for unrecognized operators

def apply_operator(op, val1, val2=None):
    """Apply logical operators."""
    # Perform the operation based on the operator type
    if op == 'not':
        return not val1
    if op == '^':  # AND
        return val1 and val2
    if op == 'v':  # OR
        return val1 or val2
    if op == '->':  # IMPLIES
        return (not val1) or val2
    if op == '<->':  # EQUIVALENT
        return val1 == val2
    return None  # Return None for unrecognized operators

def evaluate(tokens, truth_values):
    """Evaluate a logical expression using tokens and truth values for p and q."""
    values = []  # Stack for truth values
    ops = []  # Stack for operators

    i = 0
    while i < len(tokens):
        token = tokens[i]

        if token in ['p', 'q']:  # Push truth values for p and q
            values.append(truth_values[token])
        elif token == '(':
            ops.append(token)  # Push opening parenthesis to ops
        elif token == ')':
            if '(' not in ops:  # Check for mismatched parentheses
                raise ValueError("Error: Mismatched parentheses.")
            while ops and ops[-1] != '(':
                op = ops.pop()  # Pop operator from ops
                if op == 'not':  # Unary operator case
                    val = values.pop()
                    values.append(apply_operator(op, val))  # Apply unary operator
                else:  # Binary operator case
                    val2 = values.pop()
                    val1 = values.pop()
                    values.append(apply_operator(op, val1, val2))  # Apply binary operator
            ops.pop()  # Pop the '('
        elif token in ['not', '^', 'v', '->', '<->']:  # Operator
            while ops and precedence(ops[-1]) >= precedence(token):
                op = ops.pop()  # Pop the operator for evaluation
                if op == 'not':
                    val = values.pop()
                    values.append(apply_operator(op, val))  # Apply unary operator
                else:
                    val2 = values.pop()
                    val1 = values.pop()
                    values.append(apply_operator(op, val1, val2))  # Apply binary operator
            ops.append(token)  # Push current operator to ops
        else:
            raise ValueError(f"Error: Unrecognized token '{token}'")  # Handle unrecognized tokens
        i += 1

    # Apply remaining operators after processing all tokens
    while ops:
        op = ops.pop()
        if op == 'not':
            val = values.pop()
            values.append(apply_operator(op, val))
        else:
            val2 = values.pop()
            val1 = values.pop()
            values.append(apply_operator(op, val1, val2))

    return int(values[-1])  # Return the final evaluated result

def tokenize(expression):
    """Convert a logical expression string into a list of tokens."""
    tokens = []
    i = 0
    while i < len(expression):
        if expression[i].isspace():
            i += 1  # Skip whitespace
            continue
        if expression[i:i+2] == '->' or expression[i:i+3] == '<->':
            # Handle two-character operators
            tokens.append(expression[i:i+3] if expression[i:i+3] == '<->' else '->')
            i += 3 if expression[i:i+3] == '<->' else 2
        elif expression[i:i+3] == 'not':
            tokens.append('not')  # Handle 'not' operator
            i += 3
        elif expression[i] in ['p', 'q', '^', 'v', '(', ')']:
            tokens.append(expression[i])  # Add single-character tokens
            i += 1
        else:
            raise ValueError(f"Error: Unrecognized token '{expression[i]}'")  # Handle unrecognized tokens
    return tokens  # Return the list of tokens

def print_full_solution(logic_operation, values_p, values_q):
    """Generate and print the truth table."""
    column_width = 5

    print(f'"{logic_operation}"')  # Print the logical operation being evaluated
    print("+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 7) + "+")
    print(f'|  {"P".rjust(column_width - 3)}   |  {"Q".rjust(column_width - 3)}   | {"Result".rjust(column_width + 3)}   |')
    print("+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 7) + "+")

    for i in range(len(values_p)):
        truth_values = {'p': values_p[i], 'q': values_q[i]}  # Create a dictionary for truth values
        try:
            tokens = tokenize(logic_operation)  # Tokenize the logical expression
            result = evaluate(tokens, truth_values)  # Evaluate the expression
            # Print the current row of the truth table
            print(f'|{str(values_p[i]).rjust(column_width - 1)}   |{str(values_q[i]).rjust(column_width - 1)}   ', end="")
            print(f'| {str(result).rjust(column_width + 1)}     |')
        except ValueError as ve:
            print(f"Error: {ve}")  # Handle evaluation errors

    print("+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 2) + "+" + "-" * (column_width + 7) + "+")
    print()  # Print a newline for better formatting

def simplify_expression(expression):
    """Simplify the expression by removing unnecessary parentheses or applying basic rules."""
    # This function can be expanded with more advanced simplifications
    expression = expression.replace("not not ", "")  # Remove double negations
    return expression  # Return the simplified expression

def main():
    """Main function to interact with the user."""
    truth_values_p = [1, 1, 0, 0]  # Truth values for variable p
    truth_values_q = [1, 0, 1, 0]  # Truth values for variable q

    # Welcome message and instructions for the user
    print("\nWelcome to the Enhanced Logic Expression Evaluator!")
    print("You can input expressions using 'p' and 'q'.")
    print("Supported operations: ^ (AND), v (OR), -> (IMPLIES), <-> (EQUIVALENT), not (NOT).")
    print("Example: (e.g., '(p ^ q) -> not p', 'p v (q ^ not p)').\n")
    print("Type 'exit' to stop at any time.\n")

    while True:
        expression_input = input("\nEnter a logic expression: ").strip().lower()  # Get user input

        if expression_input == "exit":
            print("Exiting program...")  # Exit message
            break

        # Save user input to file and create a backup
        save_input(expression_input)
        backup_file()

        # Simplify the expression
        expression_input = simplify_expression(expression_input)

        if expression_input:
            print_full_solution(expression_input, truth_values_p, truth_values_q)  # Print truth table
        else:
            print("No valid operation found. Please try again.")  # Error message for invalid input

if __name__ == "__main__":
    main()  # Run the main function
