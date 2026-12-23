import java.util.InputMismatchException;
import java.util.Locale;
import java.util.Scanner;

/**
 * Basic command-line Java Calculator.
 * Supports addition, subtraction, multiplication, and division with validation.
 *
 * Interactive mode:
 *   java Calculator
 *
 * Argument mode (handy for automated Docker checks):
 *   java Calculator 20 10 addition
 */
public class Calculator {

    public static double add(double a, double b) {
        return a + b;
    }

    public static double subtract(double a, double b) {
        return a - b;
    }

    public static double multiply(double a, double b) {
        return a * b;
    }

    public static double divide(double a, double b) {
        if (b == 0.0) {
            throw new IllegalArgumentException("Cannot divide by zero.");
        }
        return a / b;
    }

    public static double calculate(double first, double second, String operation) {
        String op = operation.trim().toLowerCase(Locale.ROOT);
        switch (op) {
            case "addition":
            case "add":
            case "+":
                return add(first, second);
            case "subtraction":
            case "subtract":
            case "-":
                return subtract(first, second);
            case "multiplication":
            case "multiply":
            case "*":
                return multiply(first, second);
            case "division":
            case "divide":
            case "/":
                return divide(first, second);
            default:
                throw new IllegalArgumentException(
                    "Invalid operation '" + operation
                        + "'. Use addition, subtraction, multiplication, or division."
                );
        }
    }

    private static String formatNumber(double value) {
        if (value == Math.rint(value) && !Double.isInfinite(value)) {
            return String.valueOf((long) value);
        }
        return String.valueOf(value);
    }

    public static void main(String[] args) {
        double first;
        double second;
        String operation;

        if (args.length == 3) {
            try {
                first = Double.parseDouble(args[0]);
                second = Double.parseDouble(args[1]);
                operation = args[2];
            } catch (NumberFormatException ex) {
                System.err.println("Error: Please provide valid numbers.");
                System.exit(1);
                return;
            }
        } else if (args.length == 0) {
            try (Scanner scanner = new Scanner(System.in)) {
                System.out.print("First number: ");
                first = scanner.nextDouble();

                System.out.print("Second number: ");
                second = scanner.nextDouble();

                System.out.print("Operation (addition/subtraction/multiplication/division): ");
                operation = scanner.next();
            } catch (InputMismatchException ex) {
                System.err.println("Error: Please enter valid numeric input.");
                System.exit(1);
                return;
            }
        } else {
            System.err.println("Usage: java Calculator [<first> <second> <operation>]");
            System.exit(1);
            return;
        }

        try {
            double result = calculate(first, second, operation);
            System.out.println("Result: " + formatNumber(result));
        } catch (IllegalArgumentException ex) {
            System.err.println("Error: " + ex.getMessage());
            System.exit(1);
        }
    }
}
