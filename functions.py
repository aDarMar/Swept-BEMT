from os import path
import re

def read_input(file_path):
    iptpth = path.join(path.dirname(path.realpath(__file__)), file_path) # It makes sure that the file is taken from the absolute path since the working path can be different
    with open(iptpth) as ipt:
        # Skips File Header
        next(ipt)
        next(ipt)
        dts = []
        idxp = []
        for k,line in enumerate(ipt):
            idx = line.find('#')
            idx2 = line.find(',')
            if idx == -1:
                print('Error, wrong input file. # marker not found')
                break
            if idx < idx2 or idx2 == -1:
                dts.append( float(line[:idx]) )
            else:
                lin_aux = line
                while idx2 > -1 or idx2 > idx:
                    idx2 = lin_aux.find(',')
                    idx = lin_aux.find('#')
                    if idx2 == -1:
                        dts.append( float(lin_aux[:idx]) )
                        break
                    
                    dts.append( float(lin_aux[:min(idx,idx2)]) )
                    lin_aux = lin_aux[idx2+1:]
                    
            #for i, val in enumerate(line.split('#')):
                #print(i)
                #print(val)
                
    return dts

    import re

def estrai_dati(file_path):
    iptpth = path.join(path.dirname(path.realpath(__file__)), file_path)
    variabili_numeriche = []
    nomi_file = []

    # Apertura del file per la lettura
    with open(iptpth, 'r') as file:
        for line in file:
            # Rimuove spazi bianchi iniziali e finali
            line = line.strip()

            # Se la riga contiene un percorso file (determinato da lettere seguite da .)
            if re.search(r'\.txt$', line):
                # Se la riga termina con un file, estrai il nome del file
                nomi_file.append(line.split()[-1])
            
            # Cerca tutte le variabili numeriche nella riga (interi e decimali)
            numeri = re.findall(r'-?\d+(\.\d+)?', line)
            for numero in numeri:
                variabili_numeriche.append(float(numero))  # Converti in float

    return variabili_numeriche, nomi_file