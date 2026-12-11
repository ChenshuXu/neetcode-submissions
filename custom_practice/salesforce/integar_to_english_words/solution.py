mapping = {
    0: 'zero',
    1: 'one',
    2: 'two',
    3: 'three',
    4: 'four',
    5: 'five',
    6: 'six',
    7: 'seven',
    8: 'eight',
    9: 'nine',
    10: 'ten',
    11: 'eleven',
    12: 'twelve',
    13: 'thirteen',
    14: 'fourteen',
    15: 'fifteen',
    16: 'sixteen',
    17: 'seventeen',
    18: 'eighteen',
    19: 'nineteen',
}

mapping_10 = {
    1: 'ten',
    2: 'twenty',
    3: 'thirty',
    4: 'forty',
    5: 'fifty',
    6: 'sixty',
    7: 'seventy',
    8: 'eighty',
    9: 'ninety',
}

# 0 - 99
def convert_100(number):
    if number < 20:
        return mapping[number]
    
    digit_10 = number // 10
    digit_1 = number % 10
    if digit_1 == 0:
        return mapping_10[digit_10]
    return mapping_10[digit_10] + ' ' + mapping[digit_1]

# 0 - 999
def convert_1000(number):
    digit_100 = number // 100
    rest_digit = number % 100
    
    if digit_100 != 0:
        return 

print(convert_100(0))
print(convert_100(10))
print(convert_100(19))
print(convert_100(79))
print(convert_100(50))