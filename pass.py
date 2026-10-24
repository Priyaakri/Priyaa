syudent={
    "Priya":80,
    "Lovely":90,
    "Neha":70,
    "Ruhi":25

}
for name,marks in syudent.items():
    if marks>=30:
     print(name,"-Passed")
else:
    print(name,"-Failed")
