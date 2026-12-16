\* sale_box *\
Minimize
OBJ: Q
Subject To
_C1: x_0_0 + x_0_1 = 1
_C2: - Q + z_0 <= 0
_C3: - w_0 + 3 w_2 - 10000 x_0_0 + z_0 >= -10000
_C4: - w_0 + 3 w_2 + 10000 x_0_0 + z_0 <= 10000
_C5: - 2 w_0 + 4 w_2 - 10000 x_0_1 + z_0 >= -10000
_C6: - 2 w_0 + 4 w_2 + 10000 x_0_1 + z_0 <= 10000
Bounds
 Q free
 -1 <= w_0 <= 1
 -1 <= w_2 <= 1
 z_0 free
Binaries
x_0_0
x_0_1
End
