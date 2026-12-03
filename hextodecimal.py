hexes = open("hexfile.dat", "r").read().split("\n")
rows, cols = len(hexes), 32
array_2d = [[0 for _ in range(cols)] for _ in range(rows)]

for i, hex_row in enumerate(hexes):
    for j in range(len(hex_row)):
        binary = bin(int(hex_row[j], 16))[2:].zfill(4)
        for k in range(4):
            array_2d[i][4*j+k] = binary[k]

array_2d_string = "\n".join([f"{hex_val} -> {''.join(map(str, row))} ->" for hex_val, row in zip(hexes, array_2d)])

print(array_2d_string)