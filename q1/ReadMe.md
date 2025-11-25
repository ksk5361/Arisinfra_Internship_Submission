# MATHEMATICAL EXPRESSION EVALUATOR



1. ## AI MODEL DECLARATION



* Model Used: Gemini 2.0 Flash (Simulated)
* Usage Strategy: Used AI to generate the two-stack algorithm logic, the helper function for integer division, and the automated test cases.



## 2\. DEPENDENCIES

This solution utilizes the Python Standard Library only. No external packages are required.



* Runtime: Python 3.6+
* External Packages: None



## 3\. APPROACH \& LOGIC



Algorithm: Two-Stack Iterative Parser (Dijkstra's Shunting Yard Variant)

We utilize a Two-Stack approach to evaluate the expression in a single pass O(N). This avoids the recursion depth limits of Recursive Descent and the object creation overhead of building a full Abstract Syntax Tree (AST).



##### Core Components:



1. Values Stack: Stores the integer numbers.
2. Ops Stack: Stores operators (+, -, \*, /, ().
3. Precedence Map: Defines the hierarchy of operations (Multiplication/Division > Addition/Subtraction).



##### Execution Flow:



1. Iterate through the string character by character.
   
2. Digits: If a digit is found, parse the full number (handling multiple digits) and push to the Values Stack.
   
3. Open Parenthesis (: Push directly to Ops Stack.
   
4. Close Parenthesis ): Solve the sub-expression. Pop operators and operands and compute results until the matching ( is found.
   
5. Operators: Before pushing a new operator, check the Ops Stack. If the top of the stack has greater or equal precedence, process the top operator immediately. This ensures standard mathematical order of operations (e.g., in 2+3\*4, \* is processed before +).
   
6. Cleanup: After the loop, process any remaining operators in the stack.



##### Why this approach?



Performance: It runs in linear time O(N).



Memory Safety: It uses linear space O(N) but stays within the heap, avoiding stack overflow errors common in deep recursion.



Robustness: Explicitly handles operator precedence and left-to-right associativity.



## 4\. HOW TO RUN (MAC/LINUX)



Prerequisites

Ensure Python 3 is installed:

python3 --version



Execution

To run the interactive CLI:

python3 expression_evaluator.py



To run the automated test suite immediately:

python3 expression_evaluator.py --test



Usage

Once the program is running, simply type your mathematical expression and hit Enter or type test to test predefined test cases.



Enter expression: 2 + 3 \* 4

Result: 14





## 5\. COMPLEXITY ANALYSIS



##### Time Complexity: O(N)



* N is the length of the expression string.



* We iterate through the string exactly once.



* Each element (number or operator) is pushed onto the stack once and popped once.



* Therefore, the total operations are proportional to the length of the input.



##### Space Complexity: O(N)



* In the worst case (e.g., (1+(2+(3+...))), the stacks will store operations proportional to the size of the input.



* We store numbers and operators in two separate lists (stacks), resulting in linear space usage.
