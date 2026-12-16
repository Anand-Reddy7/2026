nums = [0, 1, 0, 3, 12]

left = 0
right = 1
while right < len(nums):
    if nums[left] < nums[right]:
        nums[left], nums[right] = nums[right], nums[left]
        left += 1
        right += 1
    else:
        right += 1

print(nums)