from Rotor_Classes import rotor as prop
from functions import calc_prop
from math import pi
import os

#in = []
print('------------------ Rotor Calculation Routine ------------------')

calc_prop( 'NACA_TM.txt' )





input = read_input('NACA_TM.txt')

V_ifty = input[0]*input[5]/60*input[6]
PROP1  = prop(V_ifty,input[5]*2*pi/60,0,90,input[4],input[0],"NACA_TM_blade_elems.txt",input[2],input[3],input[1]) #prop(in[0],in[1],in[2],in[3],in[4])
#(self,V_ifty = V_ift_DEF,rotflag = 0, alpha = 90,h = 0,D = R_DEF*2,ipt_geom = ipt_fld,D_hub = 0,teta0 = teta0_DEF):
PROP1  = prop(V_ifty,input[5]*2*pi/60,0,90,input[4],input[0],"NACA_TM_blade_elems.txt",input[2],input[3],input[1])
# J_vec = J_DEF,omega = omega_DEF,h = 0,D = R_DEF*2,name_proj = name_def, ipt_geom = ipt_fld, ipt_drag = drag_def, dr = 0.1, interp_type = 'linear', D_hub = 0,teta0_vec = teta0_DEF,N = N_DEF, rotflag = 0, alpha = 90
print('End')


