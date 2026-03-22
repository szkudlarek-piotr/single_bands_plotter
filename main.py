import math
import os
import matplotlib.pyplot as plt
inch_to_cm = 2.54

systems = {"system_name": "Name in the plot header"}

curdir = input("Paste the path to the folder containing the necessary files:\n")

#identyfikuje który plik jest któy - musiałem je odpowiednio ponazywć
bandir = os.path.join(curdir, "band.out")
for i in os.listdir(curdir):
    if "scf" in i:
        scfdir = os.path.join(curdir,i)
    if "nscf" in i:
        nscfdir = os.path.join(curdir,i)
    if "dos" in i:
        dosdir = os.path.join(curdir,i)

for i in systems:
    if i in curdir:
        system_here = systems[i]
        break


fig, (ax1, ax2) = plt.subplots(1, 2, gridspec_kw={'width_ratios': [3, 1]})
fig.set_figwidth(40 / inch_to_cm)
fig.set_figheight(22 / inch_to_cm)
#czytam pierwzy plik i wyciiągam z niego energię Fermiego
scfr = open(scfdir, "r")
scftxt = scfr.readlines()
for line in scftxt:
    if "the Fermi energy is" in line:
        scf_fermi = float(line.split()[-2])
        break

bandr = open(bandir, encoding="utf8")
bantxt = bandr.readlines()
for line in bantxt:
    if "End of band structure calculation" in line:
        start_line = bantxt.index(line) + 2
        break
oldx = 0
oldy = 0
oldz = 0
x_coor = [0]

bands = {}
#póki co dla sześciennej komórki
line_number = start_line
while True:
    line = bantxt[line_number]
    if "init_run" in line:
        break
    else:
        if len(line.split()) > 1:
            if line.split()[0] == "k":
                new_point = []
                newx = float(line.split()[2])
                newy = float(line.split()[3])
                newz = float(line.split()[4])
                xdif = (newx - oldx)**2
                ydif = (newy - oldy)**2
                zdif = (newz - oldz)**2
                new_coor = x_coor[-1] + math.sqrt(xdif + ydif + zdif)
                x_coor.append(new_coor)
                oldz = newz
                oldy = newy
                oldx = newx
                for j in range(line_number + 2, len(bantxt)):
                    energies_line = bantxt[j]
                    if energies_line.strip() == "":
                        line_number = j + 1
                        break
                    else:
                        for k in energies_line.split():
                            new_point.append((float(k) - scf_fermi))
                for number in range(0, len(new_point)):
                    if number not in bands:
                        bands[number] = [new_point[number]]
                    else:
                        bands[number].append(new_point[number])



for i in bands:
    ax1.plot(x_coor[:-1], bands[i], color = 'black', linewidth = 3)
ax1.set_ylim(-10, 10)
ax1.set_xlim(0, max(x_coor))


rnscf = open(nscfdir,"r")
nscf_txt = rnscf.readlines()
for line in nscf_txt:
    if "the Fermi energy is" in line:
        nscf_fermi = float(line.split()[-2])
        break

rdos = open(dosdir, "r")
dos_txt = rdos.readlines()
dos_energies =[]
dos_values = []
for i in range(1, len(dos_txt)-1):
    line = dos_txt[i]
    dos_energies.append(float(line.split()[0])-nscf_fermi)
    dos_values.append(float(line.split()[1]))
print("Mam dos")

ax2.set_ylim(-10, 10)
ax2.set_xlim(0, 10)
ax1.set_ylim(-10, 10)

specials = ["\u0393", "X", "M", "\u0393", "Z", "R", "A", "Z", "X", "R", "M"]
x_labels = [x_coor[0], x_coor[40], x_coor[80], x_coor[120], x_coor[160], x_coor[200], x_coor[240], x_coor[280], x_coor[320], x_coor[360], x_coor[400]]
ax1.set_xticks(x_labels, specials, fontsize = 20, fontweight="bold")
ax1.axhline(0, linestyle ="dashed", alpha = 0.3, color = "black")
ax2.axhline(0, linestyle ="dashed", alpha = 0.3, color = "black")
ax2.plot(dos_values, dos_energies, color = "black", linewidth=3)
ax1.set_ylabel("E-E$_F$ (eV)", fontsize=20, fontweight="bold")
ax2.set_xlabel("DOS [states/eV/unit]", fontweight="bold", fontsize = 20)
ax1.set_yticks([-10, -5, 0, 5, 10], [-10, -5, 0, 5, 10], fontsize = 20, fontweight="bold")
ax2.set_yticks([], [])
ax2.set_xticks([0, 2, 4, 6, 8, 10], [0, 2, 4, 6, 8, 10], fontsize = 20, fontweight="bold")
for i in x_labels:
    ax1.axvline(i, linestyle ="dashed", alpha = 0.3, color = "black")

doping_title = "{} system doped by {}%".format(system_here, curdir.split(os.sep)[-2])

plt.suptitle(title, fontsize = 26, fontweight="bold")

plt.subplots_adjust(left=0.07, bottom=0.1, right=0.95, top=0.955)

plt.show()