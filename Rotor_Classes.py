ipt_fld = "blade_elems.txt"
import os
class rotor:
    def __init__(self,V_ifty = 0,rotflag = 0, alpha = 90,h = 0,D = 1,ipt_geom = ipt_fld,D_hub = 0):
        self.V_ifty = V_ifty # Free-stream velocity
        if rotflag == 0:
            # uses propeller convenction
            self.alpha  = 90 - alpha # transforms propeller angle of attack to rotor angle of attack
        else:
            self.alpha = alpha
        self.h = h
        # TODO CALCOLO GRANDEZZE ATMOSFERA STANDARD

        # Geometry
        self.D = D
        self.blades = blade(self.D*0.5,D_hub,ipt_geom)
    def prandtl_tiploss(self):

    def trapezoidal_int(self):

    def 

class blade:
    def __init__(self,R = 0.5,Dhub = 0,ipt_geom = ipt_fld):
        self.R        = R # blade radius TODO: CONTROLLA SE PER BLADE INTENDE 1 o MEZZA PALA
        self.ipt_geom = ipt_geom 
        self.bldel    = []
        self.read_input_file()

    def read_input_file(self):
        inp = [[],[],[],[],[],[],[],[],[],[]]
        iptpth = os.path.join(os.path.dirname(os.path.realpath(__file__)), self.ipt_geom) # It makes sure that the file is taken from the absolute path since the working path can be different
        with open(iptpth) as ipt:
            # Skips File Header
            next(ipt)
            next(ipt)
            # Starts parsing file
            k = 0
            for line in ipt:
                for i, val in enumerate(line.split()):
                    inp[i].append(float(val))
                self.bldel.append(blade_element(inp[0][k],inp[1][k],inp[2][k],inp[3][k],inp[4][k],inp[5][k],inp[6][k],inp[7][k],inp[8][k]))
                k += 1
class blade_element:
    def __init__(self,sol = 1,rbar = 0,teta_r = 0,swp_c4 = 0,Cla = 0.1,Cl0 = 0,Cls = 1,Clmax = 1.2,alp_mx = 10):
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
        self.sol    = sol
        self.rbar   = rbar
        self.teta_r = teta_r
        self.swp_c4 = swp_c4
        self.Cla    = Cla
        self.Cl0    = Cl0
        self.Cls    = Cls
        self.Clmax  = Clmax
        self.alp_mx = alp_mx


        self.Cd_cfs
        self.Mcr
        self.Kdrag

        def Cleval(self,alpha,M)
            #Cleval: evaluates section Cl at given alpha
            if alpha < self.Cls/self.Cla
                Cl_0 = self.Cla*alpha
            else if alpha < alp_mx
                Cl_0
            else
                print('Warning: section is stalled, unreliable data')
                Cl_0 = Clmax
            return Cl*cos(self.swp_c4)/sqrt( 1-( M*cos(self.swp_c4) )**2 ) #Compressibility + Sweep Correction CONTROLLA CHE TIPO DI ALPHA USAAAAAAAAAAAA

        def Cdeval(self,Cl,Re,M)
            Cd = 0
            for i,cfs in enumerate(self.Cd_cfs)
                Cd += cfs*Cl**i
            if M > self.Mcr
            # Compressibility TODO: CORRECT FOR SWEEP
                Cd += self.Kdrag*(M - self.Mcr)**4
            return Cd

        def Prandtl_tiploss(self,lam = 0,N = 1):
            #Prandtl_tiploss: function that returns the value of the Prandt Tipp-Loss factor for a given section
            # INPUT
            #   lam: V/(Omega*R) Tip speed 
            #   N  : Blade number
            phiT = atan(lam)
            if phiT == 0
                return 0
            return 2/pi * acos( exp( ( ( self.rbar-1 )*N )/( 2*sin(phiT) ) ) )

        def BEMT_rot_ind(self,lam = 0,teta0 = 0,R = 0.5, V_ifty = 1,omega = 0,N = 1 ):
            # Function that returns the alpha_i using the BEMT theory for small angles
            phi   = V_ifty/(omega*self.rbar*R)
            F     = Prandtl_tiploss(lam,N)
            par1  = lam/self.rbar + self.sol*self.Cla/( 8*self.rbar*cos(phi)*F )
            rad1  = sqrt(par1**2 + self.sol*self.Cla/( 2*self.rbar*cos(phi)*F )*( self.teta_r + teta0 - phi )
            return 0.5*( -par1 + rad1 )

        def vort_ind(self,teta0 = 0,R = 0.5, V_ifty = 1,omega = 0,N = 1):
            # wt: rotational 
            lam   = V_ifty/(omega*R)
            phi   = V_ifty/(omega*self.rbar*R)
            vt    = omega*R # Tip speed
            teta  = ( self.teta_r + teta0 )*180/pi
            F     = Prandtl_tiploss(lam,N)
            wt0   = self.BEMT_rot_ind( lam,teta0,R,V_ifty,omega )
            wt    = wt0
            maxit = 100 # max iterations for newton method
            itct  = 0   # Iterations counter
            err   = 0.1 # Max tolerance
            while abs(y/dy) > err or itct > maxit 
                # Equation C-17
                wa    = 0.5*sqrt( V_ifty**2 + ( 4*wt*( (omega*R*self.rbar) - wt ) ) ) - V_ifty # wa: axial induction
                term1 = lam + sqrt( lam**2 + ( 4*wt/vt*( x-(wt/vt) ) ) )
                if wa < 0 or term1 < 0
                    break
                term2 = teta - atan(wt/wa)
                term3 = sqrt( 0.25*term1**2 + ( self.rbar-wt/vt )**2 )
                term4 = 8*self.rbar*F*wt/vt
                # Derivatives with respect to wt
                d_tm2 = -2/( (wa*2)**2+(4*wt**2) ) * ( wa*2 - ( wt*( (2*omega*R*self.rbar) -(4*wt) )/(wa*2+V_infty) ) )
                d_tm3 = ( term1*( self.rbar/vt - 2*wt/(vt**2) ) / (2*(term1-vlam) )  +  ( wt/(vt**2) )-(self.rbar/vt) )/term3
                d_tm4 = 8*self.rbar*F/vt
                # y = wt - f(wt)
                y    = self.sol*self.Cla*term2*term3 - term4 # it is the implicit equation of (C-17) with wt*8*sig*r/R*F/vt
                dy   = self.sol*self.Cla*( term2*d_tm3 + term3*d_tm2 ) - d_tm4
                wt  -= y/dy # Newton-Raphson
                itct += 1
            if abs(y/dy) > err
                print('wt did not reach convergence')
                wt = wt0 # Uses wt from BEMT

            wa    = 0.5*sqrt( V_ifty**2 + ( 4*wt*( (omega*R*self.rbar) - wt ) ) ) - V_ifty # wa: axial induction
            alp_i = arctan(wt/wa) - phi
            return wa, wt, alp_i
    def sect_th_pow(self,V_ifty = 0,teta0 = 0,R = 0.5,V_ifty = 1,omega = 0,N = 0):
        # FINIREEEE VEDERE MCCOrmick
        lam = V_ifty/(omega*R)
        _,_,alp_i = self. vort_ind( self,teta0,R,V_ifty,omega,N )
        Cl = self.Cleval(alpha,M)
        Cd = self.Cdeval(Cl,Re,M)
        dCT = pi/8*( J**2 + (pi*self.rbar)**2 )*self.sol*( Cl*cos(phi+alp_i) - Cd*sin(phi+alp_i) )
        