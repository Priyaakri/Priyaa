def calculate_average(numbers):
    total = sum(numbers)
    average = total / len(numbers)
    return average

numbers = [10, 20, 30, 40, 50,55,65]  
average = calculate_average(numbers)
print("The average is:", calculate_average(numbers))