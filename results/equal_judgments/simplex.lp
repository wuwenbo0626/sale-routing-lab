\* sale_simplex *\
Minimize
OBJ: Q
Subject To
_C1: x_0_0 + x_0_1 + x_0_2 + x_0_3 = 1
_C10: - 4 w_0 + 3 w_2 + 7 x_0_3 + z_0 <= 7
_C2: - Q + z_0 <= 0
_C3: - w_0 + 3 w_2 - 7 x_0_0 + z_0 >= -7
_C4: - w_0 + 3 w_2 + 7 x_0_0 + z_0 <= 7
_C5: - 2 w_0 + 3 w_2 - 7 x_0_1 + z_0 >= -7
_C6: - 2 w_0 + 3 w_2 + 7 x_0_1 + z_0 <= 7
_C7: - 3 w_0 + 3 w_2 - 7 x_0_2 + z_0 >= -7
_C8: - 3 w_0 + 3 w_2 + 7 x_0_2 + z_0 <= 7
_C9: - 4 w_0 + 3 w_2 - 7 x_0_3 + z_0 >= -7
fix_weight_scale: w_0 + w_1 + w_2 = 1
Bounds
 Q free
 w_0 <= 1
 w_1 <= 1
 w_2 <= 1
 z_0 free
Binaries
x_0_0
x_0_1
x_0_2
x_0_3
End
