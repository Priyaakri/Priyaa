numbers=[10, 20, 30, 40, 50,30,20,60,55,45,55]
new_list=[]
for num in numbers:
    if num not in new_list:
        new_list.append(num)
print("Original list:", numbers)
print("List after removing duplicates:", new_list)