nums = [2, 4, 6, 8, 10, 12]
k = 3

sum = 0
init = 0
for i in range(init, k):
    sum = sum + nums[i]
    init += 1

print(sum)