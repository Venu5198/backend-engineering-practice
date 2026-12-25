import json  # unused-import

def CalcSum(A,B):
    unusedTemp = 999  # unused-variable
    try:
        return A + B
    except Exception:  # broad-exception-caught
        return 0
