##AI-Assisted Coding – Bug Found and Fixed

1. Objective

To understand how Generative AI can help identify and fix errors in Python code.

2. Buggy Code (Before Fix)

prices = [100, 200, 300]
def calculate_total(prices):
    total = 0
    for price in prices:
        total = price
    return total
print(calculate_total(prices))

3. AI Prompt Used

“Find the bug in this Python code. Explain why the output is incorrect and provide the corrected code.”

4. Bug Identified

The variable total was overwritten in every loop iteration instead of adding each price.

Therefore, the function returned only the last price instead of the sum of all prices.

5. Corrected Code (After Fix)

prices = [100, 200, 300]
def calculate_total(prices):
    total = 0
    for price in prices:
        total += price
    return total
print(calculate_total(prices))

6. Test Result

Input: [100, 200, 300]

Before Fix Output: 300

Expected Output: 600

After Fix Output: 600

Status: Passed after correction.

7. Learning Outcome

I learned how AI-assisted coding can help identify programming errors, explain the cause of bugs, and suggest corrected code. I also learned the importance of testing code after making corrections.
