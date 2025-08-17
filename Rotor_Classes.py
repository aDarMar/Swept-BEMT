import os
from math import pi, sin, cos, exp, acos, sqrt, atan, ceil, floor
from numpy import log, log10, linspace
from datetime import datetime
import matplotlib.pyplot as mplot

# Definition of default input arguments
ipt_fld,name_def,drag_def = "blade_elems.txt","Test_Case","drag_data.txt"
J_DEF,omega_DEF,R_DEF,N_DEF,teta0_DEF,wt_DEF,wa_DEF = 0,1,1,1,0,0,0 # all unit are SI
itst = ['rbar', 'dCTa', 'dCPa', 'Mach', 'Reyn', 'Clft', 'drag', 'phio', 'phie', 'teta', 'soli'] #["Sect","rbar"," M  "," Re "," Cl "," Cd ", "phi ","phie","teta","sol","dCT","dCP"]
head_sint = ['Jadv',' CT ',' CP ']
# [self.rbar, dCT, dCP, M, Re, Cl, Cd, self.phi*180/pi, phi_e*180/pi, (teta0 + self.teta_r)*180/pi, self.sol]
class rotor:
    def __init__(self,J_vec = J_DEF,omega = omega_DEF,h = 0,D = R_DEF*2,name_proj = name_def, ipt_geom = ipt_fld, ipt_drag = drag_def, dr = 0.1, interp_type = 'linear', D_hub = 0,teta0_vec = teta0_DEF,N = N_DEF, rotflag = 0, alpha = 90):
        
        self.name   = name_proj # Project Name
        
        #self.V_ifty = V_ifty    # Free-stream velocity
        #self.teta0  = teta0     
        
        
        if rotflag == 0:
            # uses propeller convenction
            self.alpha  = 90 - alpha # transforms propeller angle of attack to rotor angle of attack
        else:
            self.alpha = alpha
        self.h = h
        # Geometry
        self.N      = N         # Number of Blades
        self.D      = D         # Disk Diameter [m]
        self.blades = blade(self.D*0.5,D_hub,dr,ipt_geom,ipt_drag,interp_type)
        #
        self.omega = omega     # Rotor angular speed [rad/s]
        teta0_vec  = self.range_inp(teta0_vec)  # root pitch angle [deg]
        J_vec      = self.range_inp(J_vec)      # Advance Ratio
        # Performance Calculation
        coeffs = [ [],[] ]
        for iT in range( len(teta0_vec) ):
            self.teta0 = teta0_vec[iT]
            for iJ in range( len(J_vec) ):
                self.V_ifty = J_vec[iJ]*(self.omega*0.5/pi)*2*self.D*0.5
                CT_temp,CP_temp = self.aero_calc()
                coeffs[0].append(CT_temp)
                coeffs[1].append(CP_temp)
        self.write_out(coeffs,teta0_vec,J_vec)
        self.plot_res(teta0_vec,J_vec,coeffs)
    def range_inp(self,vec):
        #range_inp: function that builds the input vector of flight conditions from data contained in input file. If three numbers are specified, than the first two are
        #   the extremes of the interval and the third is the number of samples in that intervals. Otherise it takes the input numbers as the vector
            if len(vec) == 3:
                return linspace( vec[0],vec[1],int(vec[2]) )
            else:
                return vec

    def atmosisa(self,h = 0):
        Lh = 0.0065
        R  = 287.05
        if h < 11000:
            # Troposphere
            T = 288.15 - Lh*h
            p = 101325*( 1-Lh*h/288.15 )**( 9.8067/(R*Lh) ) # Results in Pa
        elif h < 20000:
            # Chemosphere
            T  = 216.65
            pT = 101325*( 1-Lh*11000/288.15 )**( 9.8067/(R*Lh) ) # Pressure at end of Troposphere
            p  = pT*exp( -g*(h-11000)/(R*T) )
        else:
            print('WARNING: Out of range')
            return
        # Speed of Sound
        a_s  = sqrt( 1.4*R*T )
        # Density
        rho  = p/(R*T)
        # Dynamic viscosity by Sutherland Law
        S,C1 = 110.4,1.458e-6
        mu   = C1*T**(3/2)/(T+S)
        return T,p,a_s,rho,mu

    def trapezoidal_int(self,x = 0, fx = 0 ):
        if len(x) != len(fx):
            print('Inconsistent input sizes. x and f(x) sampled vectors have different number of elements')
            return
        sum = 0
        for i in range( len(x)-1 ):
            sum += 0.5*( fx[i+1] + fx[i] )*( x[i+1] - x[i] )
        return sum

    def write_out(self,CTCP,teta,J):
        dt        = str(datetime.now().strftime("%H_%M_%S"))
        name_file = f"{self.name}_{dt}.prop"
        optpth    = os.path.join(os.path.dirname(os.path.realpath(__file__)), f"Output\\{name_file}")

        # Writes Table Header
        head = ''
        for h in head_sint:
            head = f"{head}{h}\t"
        
        # Creates output file
        with open(optpth,'w') as fl:
            fl.write(f"Code Run at : {dt}\n")
            fl.write(f"Project name:{self.name}\n")
            fl.write(f"{head}\n")
            for nT,iT in enumerate(teta):
                fl.write(f"Ref. Pitch:{iT}°\n")
                for iJ,Jval in enumerate(J):
                    lin = f"{self.rnd(Jval)}\t"
                    for out in CTCP:
                        #ot  = self.rnd_out(out[iJ])
                        lin = f"{lin}{self.rnd(out[iJ+len(J)*nT])}\t"
                    lin = f"{lin}\n"
                    fl.write(lin)

    def rnd(self,val,sig = 3):
        ndig = floor( log10( abs( val ) ) )
        if abs(ndig) > 2:
            val = round( val*10**(-ndig),sig )
            return f"{val}E{ndig}"
        else:
            val = round(val,sig - ndig - 1)
            if sig - ndig - 1 > 0:
                return f"{val}"
            else:
                return f"{int(val)}"
    
    def plot_res(self,teta,J,CPCT):
        fig, ax = mplot.subplots()             # Create a figure containing a single Axes.
        #fig1 = mplot.figure.Figure() # Defining igure object
        #ax1  = mplot.axes.Axes(fig1)

        for iT,t in enumerate(teta):
            for out in CPCT:
                ax.plot(J,out[len(J)*iT:len(J)*(iT+1)],label=f"teta = {t}°")
        ax.legend()
        ax.set_xlabel('J')
        mplot.show()

    def write_outOLD(self,out,CT,CP):
        dt        = str(datetime.now().strftime("%H_%M_%S"))
        name_file = f"{self.name}{dt}.out"
        optpth    = os.path.join(os.path.dirname(os.path.realpath(__file__)), f"Output\name_file")
        with open(optpth,'w') as fl:
            fl.write(f"Code Run at: {dt}\n")
            fl.write(f"Project name:{self.name}")
            fl.write(f"CT: {CT}\n")
            fl.write(f"CP: {CP}\n")
            head = ''
            for h in itst:
                head = f"{head}{h}\t"
            fl.write(f"{head}\n")
            for k in range( len(out[0][:]) ):
                linw = f"000{k}\t"
                for rw in out:
                    ndig = ceil( log10( abs(rw[k]) ) )
                    ot   = round( rw[k],4-ndig )
                    if abs ( floor(log10( abs(rw[k] )) ) ) > 1:
                        ot = f"{ round( rw[k]/( 10**( floor(log10( abs( rw[k] ) ) ) ) ),4-1 ) }E{ floor(log10( abs(rw[k] )) ) }"
                    linw = f"{linw}{ ot }\t"
                fl.write(f"{linw}\n")

    def aero_calc(self):
        #
        _,_,a_s,rho,mu = self.atmosisa(self.h)
        res = [ [],[],[],[],[],[],[],[],[],[],[] ]
        # r/R, dCT, dCP, M, Re, Cl, Cd, phi*180/pi, phi_e*1
        for i,bld in enumerate(self.blades.bldel):
            temp = self.blades.bldel[i].sect_th_pow( self.V_ifty,self.teta0*pi/180,self.D*0.5,self.omega,self.N,mu/rho,a_s ) 
            # = V_ift_DEF,teta0 = teta0_DEF,R = R_DEF,omega = omega_DEF,N = N_DEF,nu = 1.4008e-5,a_s = 344
            for id,el in enumerate(temp):
                res[id].append(el)
        CT = self.trapezoidal_int(res[0],res[1])
        CP = self.trapezoidal_int(res[0],res[2])
        return CT,CP
        #self.write_out(res,CT,CP)

class blade:
    def __init__(self,R = R_DEF,Dhub = 0,dr = 0.1,ipt_geom = ipt_fld,ipt_drag = drag_def,inter_type = 'linear'):
        self.R        = R # blade radius TODO: CONTROLLA SE PER BLADE INTENDE 1 o MEZZA PALA
        self.ipt_geom = ipt_geom
        self.ipt_drag = ipt_drag 
        self.bldel    = []
        self.assing_sect(dr,Dhub,inter_type)

    def intep_sec(self,dr,Dhub = 0,inter_type = 'linear'):
        #interp_sec: interpolates data from input sections
        inp = [ [],[],[],[],[],[],[],[],[],[],[],[],[] ]
        # Reads Sections File
        iptpth = os.path.join(os.path.dirname(os.path.realpath(__file__)), self.ipt_geom) # It makes sure that the file is taken from the absolute path since the working path can be different
        with open(iptpth) as ipt:
            # Skips File Header
            next(ipt)
            next(ipt)
            # Starts parsing file
            for line in ipt:
                for i, val in enumerate(line.split()):
                    inp[i].append(float(val))
            # Interpolation
            npts  = round( 1/dr + 1 )
            dr_n  = 1/(npts-1)
            print( 'dr selected: '+str(dr) )
            print( 'dr obtained: '+str(dr_n) )
            print( 'Difference: '+str( abs(1-dr_n/dr)*100)+'%' ) 
            rspan = linspace(Dhub*0.5/self.R,0.98,npts)
            out   = [[],[],[],[],[],[],[],[],[],[],[],[],[]]
            out[0] = [ n+1 for n in list( range(npts) ) ]
            out[1] =  list( rspan ) 
            if inter_type == 'linear':
                #Piecewise linear interpolation
                from numpy import interp
                for iV in range( len(inp)-2 ):                                  # starts from 2 to skip clumn 0 (sections number) ad 1 that is rbar
                    out[iV+2] =  list( interp(rspan,inp[1],inp[iV+2]) ) 
            elif inter_type == 'akima':
                from scipy.interpolate import Akima1DInterpolator
                for iV in range( len(inp)-1 ):
                    itpol = Akima1DInterpolator(inp[1],inp[iV+2])
                    out[iV+2] = list( itpol(rspan) ) 
            else:
                from scipy.interpolate import CubicSpline
                for iV in range( len(inp)-1 ):
                    itpol = CubicSpline(inp[1],inp[iV+2])
                    out[iV+2] =  list( itpol(rspan) ) 
        return out

    def assing_sect(self,dr_des,Dhub = 0, inter_type = 'linear'):
        #inp = [[],[],[],[],[],[],[],[],[],[],[],[],[]]
        #iptpth = os.path.join(os.path.dirname(os.path.realpath(__file__)), self.ipt_geom) # It makes sure that the file is taken from the absolute path since the working path can be different
        inp = self.intep_sec(dr_des,Dhub,inter_type)
        for k in range( len(inp[0]) ):
            self.bldel.append(blade_element( inp[1][k],inp[2][k],inp[3][k],inp[4][k],inp[5][k],inp[6][k],inp[7][k],inp[8][k],inp[9][k],inp[10][k],inp[11][k],self.ipt_drag) )

class blade_element:
    def __init__(self,c = 1,rbar = 0,teta_r = 0,swp_c4 = 0,Cla = 0.1,Cl0 = 0,Cls = 1,Clmax = 1.2,alp_mx = 10,Mcrt = 0.8,Kdrg = 200,airID = 1,ipt_geom = 'drag_data.txt' ):
    # INPUT
    #   sol:    c(r)*N/( pi*R) solidyty
    #   rbar:   r/R
    #   teta_r: pitch angle mesured from element zero lift line 
    #   swp_c4: sweep at quarter chord
    #   Cla:    linear lift slope [1/deg]
    #   Cl0:    Cl@alpha = 0
    #   Cls:    Cl@alpha from which Cl-apha is no longer considered linear
    #   Clmax:  Cl for static stall 
    #   alp_mx: static stall angle
        self.c      = c
        self.rbar   = rbar
        self.teta_r = teta_r*pi/180
        self.swp_c4 = swp_c4*pi/180
        self.Cla    = Cla*180/pi
        self.Cl0    = Cl0
        self.Cls    = Cls
        self.Clmax  = Clmax
        self.alp_mx = alp_mx*pi/180
        self.airfID = airID
        # These variables have their values assigned in sect_th_pow
        self.sol   = 0
        self.phi   = 0
        self.Re    = 0

        self.Cd_cfs= self.read_Drag(ipt_geom)
        self.Mcr   = Mcrt
        self.Kdrag = Kdrg

    def read_Drag(self,ipt_geom = 'drag_data.txt'):
            #read_Drag: function that reads from a txt file the coefficients of a polynomial fit of the profile drag polar. Cd = dts[i]*Cl**i
            #INPUT
            #   ipt_geom: name of the file that contains drag data
        iptpth = os.path.join(os.path.dirname(os.path.realpath(__file__)), ipt_geom) # It makes sure that the file is taken from the absolute path since the working path can be different
        with open(iptpth) as ipt:
            # Skips File Header
            next(ipt)
            next(ipt)
            dts = []
            for line in ipt:
                cnt = 0
                for i, val in enumerate(line.split()):
                    if cnt == 0:
                        if float( val ) != self.airfID and cnt == 0:
                            break
                        cnt += 1
                    else:
                        dts.append(float(val))
        return dts

    def Cleval(self,alpha = 0,M = 0,radFLG = 1):
        #Cleval: evaluates section Cl at given alpha
        #   INPUT
        #   alpha:  AoA , if radFLG is not specified, it is assumed is given in [rad]
        #   radFLG: if 1 means that alpha is given in rad, otherwise in deg
        if radFLG != 1:
            alpha = alpha*pi/180
        if alpha < self.Cls/self.Cla:
            Cl_0 = self.Cla*alpha
        elif alpha < self.alp_mx:
            # TEMP
            Cl_0 = self.Cla*alpha #!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        else:
            print('Warning: section is stalled, unreliable data')
            Cl_0 = self.Clmax
        return Cl_0*cos(self.swp_c4)/sqrt( 1-( M*cos(self.swp_c4) )**2 ) #Compressibility + Sweep Correction CONTROLLA CHE TIPO DI ALPHA USAAAAAAAAAAAA

    def Cdeval(self,Cl,Re,M):
        Cd = 0
        for i,cfs in enumerate(self.Cd_cfs):
            Cd += cfs*Cl**i
        if M > self.Mcr:
        # Compressibility TODO: CORRECT FOR SWEEP
            Cd += self.Kdrag*(M - self.Mcr)**4
        return Cd

    def Prandtl_tiploss(self,lam = 0,N = 1):
        #Prandtl_tiploss: function that returns the value of the Prandt Tipp-Loss factor for a given section
        # INPUT
        #   lam: V/(Omega*R) Tip speed 
        #   N  : Blade number
        phiT = atan(lam)
        if phiT == 0:
            return 0
        return 2/pi * acos( exp( ( ( self.rbar-1 )*N )/( 2*sin(phiT) ) ) )

    def BEMT_rot_ind( self,lam = J_DEF/pi,teta0 = teta0_DEF,N = N_DEF ):
        # Function that returns the alpha_i using the BEMT theory for small angles. It returns the value of wt as given by equation C-13
        #phi   = V_ifty/(omega*self.rbar*R)
        F     = self.Prandtl_tiploss(lam,N)
        par1  = lam/self.rbar + self.sol*self.Cla/( 8*self.rbar*cos(self.phi)*F )   # B coeff i neq 4-37
        rad1  = sqrt(par1**2 + self.sol*self.Cla/( 2*self.rbar*cos(self.phi)*F )*( self.teta_r + teta0 - self.phi ) ) # C coeff in 4-37
        return 0.5*( -par1 + rad1 )

    def vort_ind(self,teta0 = teta0_DEF,R = R_DEF, V_ifty = J_DEF*omega_DEF/pi*R_DEF,omega = omega_DEF,N = N_DEF,solFLG = 0):
        # wt: rotational 
        lam   = V_ifty/(omega*R)
        #phi   = V_ifty/(omega*self.rbar*R)
        vt    = omega*R # Tip speed
        teta  = ( self.teta_r + teta0 )
        F     = self.Prandtl_tiploss(lam,N)
        wt0   = self.BEMT_rot_ind( lam,teta0,N )
        wt    = wt0
        maxit = 100 # max iterations for newton method
        itct  = 0   # Iterations counter
        err   = 1e-6 # Max tolerance
        # Initialize Newton Variables
        y     = 1
        dy    =  0.1
        while abs(y/dy) > err or itct > maxit:
            # Equation C-17
            wa    = 0.5*( sqrt( V_ifty**2 +  4*wt*( omega*R*self.rbar - wt ) )  - V_ifty ) # wa: axial induction
            term1 = lam + sqrt( lam**2 + 4*wt/vt*( self.rbar-(wt/vt) ) )
            if wa < 0 or term1 < 0:
                break
            term2 = teta - atan(wt/wa)
            term3 = sqrt( 0.25*term1**2 + ( self.rbar-wt/vt )**2 )
            term4 = 8*self.rbar*F*wt/vt
            # Derivatives with respect to wt
            d_tm2 = -2/( (wa*2)**2 + 4*wt**2 ) * ( wa*2 - ( wt*( 2*omega*R*self.rbar - 4*wt )/(wa*2+V_ifty) ) )
            d_tm3 = ( term1*( self.rbar/vt - 2*wt/(vt**2) ) / (2*(term1-lam) )  +  ( wt/(vt**2) )-(self.rbar/vt) )/term3
            d_tm4 = 8*self.rbar*F/vt
            # y = wt - f(wt)
            y    = self.sol*self.Cla*term2*term3 - term4 # it is the implicit equation of (C-17) with wt*8*sig*r/R*F/vt
            dy   = self.sol*self.Cla*( term2*d_tm3 + term3*d_tm2 ) - d_tm4
            wt  -= y/dy # Newton-Raphson
            itct += 1
        if abs(y/dy) > err:
            print('wt did not reach convergence')
            wt = wt0 # Uses wt from BEMT

        wa    = 0.5*( sqrt( V_ifty**2 +  4*wt*( omega*R*self.rbar - wt ) )  - V_ifty ) # wa: axial induction
        alp_i = atan(wt/wa) - self.phi
        if solFLG == 1:
            # SOlidity Correction
            alp_i += self.solidity_corr(V_ifty,wt,wa)
        return wa, wt, alp_i

    def solidity_corr(self,V_ifty = J_DEF*omega_DEF/pi*R_DEF,wt = wt_DEF,wa = wa_DEF,R = R_DEF,omega = omega_DEF):
        return 2*wa*(V_ift*wt)/( (V_ifty+wt)**2 + ( omega*self.rbar*R*(omega*self.rbar*R-2*wa) ) )


    def sect_th_pow(self,V_ifty = J_DEF*omega_DEF/pi*R_DEF,teta0 = teta0_DEF,R = R_DEF,omega = omega_DEF,N = N_DEF,nu = 1.4008e-5,a_s = 344):
        # FINIREEEE VEDERE MCCOrmick
        J        = V_ifty / ( omega/(2*pi)*2*R )
        VRel     = sqrt(V_ifty**2 + ( omega*self.rbar*R*cos(self.swp_c4) )**2)
        self.sol = self.c*N/(pi*R)
        self.phi = atan( V_ifty/(omega*self.rbar*R) )
        Re       = VRel*(self.c)/nu # see pg 44 of REF-1
        M        = VRel/a_s
        lam = V_ifty/(omega*R)
        _,_,alp_i = self. vort_ind( teta0,R,V_ifty,omega,N )
        alpha = (teta0+self.teta_r) - self.phi - alp_i
        Cl    = self.Cleval(alpha,M)
        Cd    = self.Cdeval(Cl,Re,M)
        phi_e = self.phi+alp_i
        dCT   = pi/8*( J**2 + (pi*self.rbar)**2 )*self.sol*( Cl*cos(phi_e) - Cd*sin(phi_e) )
        dCP   = pi**2*self.rbar/8*( J**2 + (pi*self.rbar)**2 )*self.sol*( Cl*sin(phi_e) + Cd*cos(phi_e) )
        return [self.rbar, dCT, dCP, M, Re, Cl, Cd, self.phi*180/pi, phi_e*180/pi, (teta0 + self.teta_r)*180/pi, self.sol]