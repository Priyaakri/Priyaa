numbers=[10,30,45,4,50,15]
largest=numbers[0]
smallest=numbers[0]
for num in numbers:
    if num>largest:
        largest=num
    elif num<smallest:
        smallest=num
print("Largest:", largest)
print("Smallest:", smallest)