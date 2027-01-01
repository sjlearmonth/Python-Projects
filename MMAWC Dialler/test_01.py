X_train = ["Good morning Stephen and be brave",
           "The weather is looking good today and for tomorrow",
           "Be happy as all will be well",
           "Grass is green",
           "Alfie is my dog"]

a = len(max(X_train, key=lambda x: len(x.split())).split())


print(a)



