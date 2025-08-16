from Rotor_Classes import rotor as prop
from functions import read_input
from math import pi
import os

#in = []
print('TEST')
#estrai_dati('NACA_TM.txt')
# FINIREEE
input = read_input('NACA_TM.txt')

V_ifty = input[0]*input[5]/60*input[6]
PROP1  = prop(V_ifty,input[5]*2*pi/60,0,90,input[4],input[0],"NACA_TM_blade_elems.txt",input[2],input[3],input[1]) #prop(in[0],in[1],in[2],in[3],in[4])
#(self,V_ifty = V_ift_DEF,rotflag = 0, alpha = 90,h = 0,D = R_DEF*2,ipt_geom = ipt_fld,D_hub = 0,teta0 = teta0_DEF):

print('End')


