# Le jeu, dans le petit langage de traduit.py (syntaxe Python -> Blueprint). Meme logique que Web/jeu.js.
# Constantes fournies par construit_jeu.py : S_<sprite>, SON_<nom>, MUS_<nom>, SUITE_<nom>, G_<genre>, NE, NB...

# ---- etat general
ecran = 0          # 0 titre, 1 cinematique, 2 jeu, 3 bravo, 4 fin
carte = 0
temps = 0.0
tecran = 0.0
reste = 0.0
robot = False
visite = False     # essai des menus : -visite
tvis = 0.0
nvis = 0
pause = False
etoiles = 0
coeurs = 5
fondu = 1.0
titre = 0.0
secousse = 0.0
gel = 0.0
photo = 0.0
chute = 0
tcarte = 0.0
dif = 0            # 0 facile : 5 coeurs, reprise sur place ; 1 normal : 3 coeurs, retour au debut du niveau
cmax = 5
L_on = [0] * 6     # lettres E-M-I-L-I-E du niveau en cours
N_fin = [0] * 5    # niveaux dont le mot est complet : une vie de plus chacun
ebase = 0          # etoiles au debut du niveau, a trouver dans le niveau, duree
etot = 0
ttps = 0.0
motT = 0.0
tic0 = 0
tic1 = 0
tic2 = 0
muet = False
volm = 10.0       # volumes de 0 a 10 : musique, effets et voix
volv = 10.0
sauve = -1         # carte de la derniere partie, -1 : aucune
sel = 0            # menus
mn = 0
M_e = [0] * 9
menuv = 0.0
menuh = 0.0
jvise = 0.0
# commandes
tg = False
td = False
th = False
tb = False
ts = False
tx = False
VU_s = [1] * 2       # chacun etait-il au sol, et depuis quand : image de reception
VU_t = [0.0] * 2
tc = False         # L ou R tenu : les pieds restent la, on vise
to = False
vs = False
vx_ = False
vo = False
vp = False
as_ = False
ax_ = False
ao_ = False
tenu = 0.0
# cinematique
plan = 0
planfin = 0
tplan = 0.0
apres = 0          # 0 rien, 1 boss, 2 carte suivante, 3 bravo
# joueur
jx = 0.0
jz = 0.0
jvx = 0.0
jvz = 0.0
jsens = 1.0
jsol = False
jinvul = 0.0
jfroid = 0.0
jtriple = 0.0
jlance = 0.0
jchoc = 0.0
jt = 0.0
jappui = 0.0
jtampon = 0.0
jphase = 0.0
jalpha = 1.0
jdort = 0.0
jtenu = False
jmur = False
jtab = -1
rx = 0.0
rz = 0.0
# camera, carte courante
cx = 320.0
cz = 180.0
larg = 832.0
haut = 555.0
mode = 0           # 0 a pied, 1 vol, 2 glissade
vertical = False
perso = 0          # 0 Emilie, 1 Emilie marin, 2 Emilie en pyjama
jinv = False       # marche au plafond
env = False        # dessin renverse
bsens = 1.0
niv = 0
nivh = 0.0
hf0 = 0
cinevue = [0] * 8
bossvu = False
finvue = False
# boss
bon = False
bg = 0
bx = 0.0
bx0 = 0.0
bz = 0.0
bv = 0.0
bvm = 1.0
bt = 0.0
be = 0             # 0 attend, 1 annonce, 2 frappe, 3 special
bte = 0.0
bn = 0
bfait = 0
becl = 0.0
bfini = 0.0
bfeu = 0           # feuilles de l'artichaut
bpv = 2
bfeinte = False
Kx = [0.0] * 3     # cloches du Grincheux
Kt = [0.0] * 3
Kr = [0.0] * 3
kn = 0
# ennemis
E_on = [0] * NE
E_g = [0] * NE
E_x = [0.0] * NE
E_z = [0.0] * NE
E_x0 = [0.0] * NE
E_z0 = [0.0] * NE
E_v = [0] * NE
E_s = [0.0] * NE
E_t = [0.0] * NE
E_at = [0.0] * NE
E_ec = [0.0] * NE
E_vx = [0.0] * NE
E_vz = [0.0] * NE
E_do = [0.0] * NE
E_pa = [0.0] * NE
E_an = [0.0] * NE
E_la = [0] * NE
E_ro = [0.0] * NE
# projectiles ennemis : 0 boule, 1 note, 2 cube, 3 anneau
B_on = [0] * NB
B_g = [0] * NB
B_x = [0.0] * NB
B_z = [0.0] * NB
B_z0 = [0.0] * NB
B_vx = [0.0] * NB
B_vz = [0.0] * NB
B_t = [0.0] * NB
B_p = [0.0] * NB
B_s = [0] * NB
bi = 0
# etoiles lancees
T_on = [0] * NT
T_x = [0.0] * NT
T_z = [0.0] * NT
T_vx = [0.0] * NT
T_vz = [0.0] * NT
T_t = [0.0] * NT
ti = 0
# effets : 0 etincelle, 1 poussiere, 2 Z du dodo, 3 bulle
X_on = [0] * NX
X_g = [0] * NX
X_x = [0.0] * NX
X_z = [0.0] * NX
X_vx = [0.0] * NX
X_vz = [0.0] * NX
X_t = [0.0] * NX
X_d = [0.0] * NX
X_r = [0.0] * NX
X_c = [0] * NX
xi = 0
# etoiles et coeurs a ramasser
P_on = [0] * NP
P_g = [0] * NP
P_x = [0.0] * NP
P_z = [0.0] * NP
# ambiance
A_x = [0.0] * 40
A_y = [0.0] * 40
A_v = [0.0] * 40
# traces du compagnon
Q_x = [0.0] * 34
Q_z = [0.0] * 34
Q_s = [0.0] * 34
Q_v = [0.0] * 34
qi = 0
qn = 0
rs = 0.0           # resultat de sols()
rb = 0.0
# ecran
ech = 2.0
ox = 0.0
oy = 0.0
butx0 = 0.0
butx1 = 0.0
butz = -1.0
robx = 0.0
robn = 0
trace = 0.0

# deux joueurs : les variables du joueur en cours, et celles de l'autre (o...) ; echange() passe de l'un a l'autre
duo = False
separe = False     # chacun ses commandes (en jeu seulement)
second = False     # affichage du deuxieme controleur : ne fait rien
moi = 0
bci = 0            # joueur vise par le boss
fcx = 0.0
fcz = 0.0
fcs = 1.0
fci = False
ojx = 0.0
ojz = 0.0
ojvx = 0.0
ojvz = 0.0
ojsens = 0.0
ojinvul = 0.0
ojfroid = 0.0
ojtriple = 0.0
ojlance = 0.0
ojchoc = 0.0
ojt = 0.0
ojappui = 0.0
ojtampon = 0.0
ojphase = 0.0
ojdort = 0.0
obutx0 = 0.0
obutx1 = 0.0
obutz = 0.0
orobx = 0.0
ojsol = False
ojtenu = False
ojmur = False
ojinv = False
otg = False
otd = False
oth = False
otb = False
ots = False
otx = False
otc = False
ovs = False
ovx_ = False
oas_ = False
oax_ = False
ocoeurs = 0
# a deux on s'attend : dernier appui sur, tapis roulant, appel, hors de l'image depuis
jsux = 0.0
jsuz = 0.0
ojsux = 0.0
ojsuz = 0.0
jporte = False
jappel = 0.0
ojappel = 0.0
perdu = 0.0
bzc = 180.0
orobn = 0
# jeu en ligne : la page de liaison (pont.js) parle a l'autre joueur, le jeu ne voit que des nombres
lien = 0           # 0 seul, 1 hote, 2 invite
lpair = False
panneau = False    # le panneau "Jouer en ligne" est ouvert
lessai = False     # essai automatique : -ligne=HOTE ou -ligne=CODE
duo0 = False
lpret = -1         # carte que l'invite a fini de preparer
lattend = 0.0
lecho = 0
lder = 0.0
lretard = False
linfo = 0
tinfo = 0.0
lhote = False      # partie creee, l'ami n'est pas encore la
lpa = False
lok = False
ltic = 0
predit = False     # deplacement devine chez l'invite : ni son, ni tir, ni degat
ppred = False
pgen = 0
psx = 0.0
psz = 0.0
rp = 0
REC = [0.0] * 1400  # nombres recus
Mt = [0] * 9       # touches de l'autre : gauche droite haut bas saut tir ok pause blocage
Mp = [0] * 9
Mq = [0] * 9
V_t = [0] * 80     # sons et effets a faire suivre
V_a = [0.0] * 80
V_b = [0.0] * 80
V_c = [0.0] * 80
V_m = [0] * 80
nv = 0


def evt(t: int, a: float, b: float, c: float):
    if lien == 1 and lpair and nv < 80:
        V_t[nv] = t
        V_a[nv] = a
        V_b[nv] = b
        V_c[nv] = c
        V_m[nv] = moi
        nv = nv + 1


def son(n: int, v: float):
    if predit and n != SON_saut:
        return
    evt(4, reel(n), v, 0.0)
    joue(n, v)


def musique(n: int):
    evt(5, reel(n), 0.0, 0.0)
    lamusique(n)


def echange():
    moi = 1 - moi
    ef = jx
    jx = ojx
    ojx = ef
    ef = jz
    jz = ojz
    ojz = ef
    ef = jsux
    jsux = ojsux
    ojsux = ef
    ef = jsuz
    jsuz = ojsuz
    ojsuz = ef
    ef = jappel
    jappel = ojappel
    ojappel = ef
    ef = jvx
    jvx = ojvx
    ojvx = ef
    ef = jvz
    jvz = ojvz
    ojvz = ef
    ef = jsens
    jsens = ojsens
    ojsens = ef
    ef = jinvul
    jinvul = ojinvul
    ojinvul = ef
    ef = jfroid
    jfroid = ojfroid
    ojfroid = ef
    ef = jtriple
    jtriple = ojtriple
    ojtriple = ef
    ef = jlance
    jlance = ojlance
    ojlance = ef
    ef = jchoc
    jchoc = ojchoc
    ojchoc = ef
    ef = jt
    jt = ojt
    ojt = ef
    ef = jappui
    jappui = ojappui
    ojappui = ef
    ef = jtampon
    jtampon = ojtampon
    ojtampon = ef
    ef = jphase
    jphase = ojphase
    ojphase = ef
    ef = jdort
    jdort = ojdort
    ojdort = ef
    ef = butx0
    butx0 = obutx0
    obutx0 = ef
    ef = butx1
    butx1 = obutx1
    obutx1 = ef
    ef = butz
    butz = obutz
    obutz = ef
    ef = robx
    robx = orobx
    orobx = ef
    eb = jsol
    jsol = ojsol
    ojsol = eb
    eb = jtenu
    jtenu = ojtenu
    ojtenu = eb
    eb = jmur
    jmur = ojmur
    ojmur = eb
    eb = jinv
    jinv = ojinv
    ojinv = eb
    eb = tg
    tg = otg
    otg = eb
    eb = td
    td = otd
    otd = eb
    eb = th
    th = oth
    oth = eb
    eb = tb
    tb = otb
    otb = eb
    eb = ts
    ts = ots
    ots = eb
    eb = tx
    tx = otx
    otx = eb
    eb = tc
    tc = otc
    otc = eb
    eb = vs
    vs = ovs
    ovs = eb
    eb = vx_
    vx_ = ovx_
    ovx_ = eb
    eb = as_
    as_ = oas_
    oas_ = eb
    eb = ax_
    ax_ = oax_
    oax_ = eb
    en = coeurs
    coeurs = ocoeurs
    ocoeurs = en
    en = robn
    robn = orobn
    orobn = en


def petit(k):
    return moi == 1 and CDUO[carte] == 4


def sol(x):
    return HF[hf0 + ent(clamp(x, 0.0, larg - 1.0))]


def plafond(x):
    return CTP[CTB0[carte] + ent(clamp(x, 0.0, larg - 1.0) / 832.0)]


def signe(x):
    return -1.0 if x < 0.0 else 1.0


def demi(k):
    return 30.0 if mode == 1 else 11.0


def milieu(k):
    return jz if mode == 1 else jz + (22.0 if petit(0) else 36.0) * (-1.0 if jinv else 1.0)


def touche(x, z, l, h):
    return abs(x - jx) < l + demi(0) and abs(z - milieu(0)) < h + (22.0 if mode == 1 else (20.0 if petit(0) else 34.0))


def approche(v, cible, pas):
    return v + clamp(cible - v, -pas, pas)


def fxn(g: int, x: float, z: float, vx: float, vz: float, d: float, r: float, c: int, t: float):
    X_on[xi] = 1
    X_g[xi] = g
    X_x[xi] = x
    X_z[xi] = z
    X_vx[xi] = vx
    X_vz[xi] = vz
    X_d[xi] = d
    X_r[xi] = r
    X_c[xi] = c
    X_t[xi] = t
    xi = (xi + 1) % NX


def eclat(x: float, z: float, n: int):
    if predit:
        return
    evt(1, x, z, reel(n))
    for k in range(n):
        a = alea(0.0, 360.0)
        v = alea(40.0, 170.0)
        fxn(0, x, z, cos(a * 0.01745) * v, sin(a * 0.01745) * v + 40.0, alea(0.2, 0.5), alea(1.0, 3.5), k % 3, 0.0)


def poussiere(x: float, z: float, n: int):
    if predit:
        return
    evt(2, x, z, reel(n))
    for k in range(n):
        fxn(1, x + alea(-8.0, 8.0), z + alea(0.0, 5.0), alea(-26.0, 26.0), alea(8.0, 34.0), alea(0.25, 0.5), alea(4.0, 10.0), 0, 0.0)


def dodo(x: float, z: float):
    evt(3, x, z, 0.0)
    for k in range(3):
        fxn(2, x + reel(k) * 4.0, z + reel(k) * 6.0, 9.0, 26.0, 1.1, 10.0 + reel(k) * 3.0, 0, reel(k) * -0.28)


def balle(g: int, x: float, z: float, vx: float, vz: float, p: float):
    B_on[bi] = 1
    B_g[bi] = g
    B_x[bi] = x
    B_z[bi] = z
    B_z0[bi] = z
    B_vx[bi] = vx
    B_vz[bi] = vz
    B_p[bi] = p
    B_t[bi] = 0.0
    B_s[bi] = S_boule if g == 0 else (S_note if g == 1 else (S_cube if g == 2 else (S_anneau if g == 3 else (S_feuille if g == 4 else S_onde))))
    bi = (bi + 1) % NB


def ennemi(i: int, g: int, x: float, z: float):
    E_on[i] = 1
    E_g[i] = g
    E_x[i] = x
    E_z[i] = z
    E_x0[i] = x
    E_z0[i] = z
    E_v[i] = GV[g]
    E_s[i] = -1.0
    E_t[i] = alea(0.0, 2.0)
    E_at[i] = alea(0.6, 1.6)
    E_ec[i] = 0.0
    E_vx[i] = 0.0
    E_vz[i] = 0.0
    E_do[i] = 0.0
    E_pa[i] = 0.0
    E_an[i] = 0.0
    E_la[i] = 0
    E_ro[i] = 0.0


def renfort(g: int, x: float, z: float, pa: float):
    fait = False
    for i in range(NE):
        if not fait and E_on[i] == 0:
            fait = True
            ennemi(i, g, x, z)
            E_pa[i] = pa


def sols(x: float, z: float):
    # sol ou plateforme juste sous (x, z)
    rs = sol(x)
    for p in range(CPL0[carte], CPL1[carte]):
        if x >= PLA[p] and x <= PLB[p]:
            hp = PLZ[p] + (PLY[p] - PLZ[p]) * (x - PLA[p]) / (PLB[p] - PLA[p])
            if abs(hp - z) < 6.0:
                rs = max(rs, hp)


def choc(dir: float):
    if predit or jinvul > 0.0 or jdort > 0.0:
        return
    coeurs = coeurs - 1
    jinvul = 1.5
    jchoc = 0.32
    secousse = 0.25
    gel = 0.05
    son(SON_aie, 1.0)
    eclat(jx, jz + 40.0, 5)
    if mode == 0:
        jvx = dir * 210.0
        jvz = -250.0 if jinv else 250.0
        jsol = False
    if coeurs <= 0:
        chute = chute + 1
        jdort = 1.3
        if duo and dif == 1:
            # en normal, on se releve tant que l'autre tient bon
            if ojdort > 0.0:
                ojdort = 1.3
            else:
                jdort = 6.0
        dodo(jx, jz + 60.0)
        journal("ROBOT repos au point de reprise", jx, jz)


def blesse(i: int, n: int, dir: float):
    if GFIXE[E_g[i]] == 1:
        son(SON_touche, 0.3)
        return
    E_v[i] = E_v[i] - n
    E_ec[i] = 0.1
    if E_v[i] > 0:
        son(SON_touche, 0.5)
        return
    E_do[i] = 0.001
    E_vz[i] = 210.0
    E_vx[i] = dir * 60.0
    son(SON_pouf, 0.7)
    gel = max(gel, 0.035)
    m = E_z[i] + GH[E_g[i]] * 0.5
    eclat(E_x[i], m, 9)
    poussiere(E_x[i], m, 6)
    dodo(E_x[i], E_z[i] + 40.0)


# ---------------------------------------------------------------- cartes et cinematiques
def pose(c: int):
    carte = c
    larg = CLARG[c]
    haut = CHAUT[c]
    mode = CMODE[c]
    vertical = CVERT[c] == 1
    perso = CPERSO[c]
    hf0 = CHF[c]


def ouvre(c: int):
    if moi == 1:
        echange()
    pose(c)
    lpret = -1
    lattend = 0.0
    musique(CMUS[c])
    if CDEB[c] == c:
        for i in range(6):
            L_on[i] = 0
            if not robot:
                drapeau(i, 0)
        ebase = etoiles
        etot = 0
        ttps = 0.0
    etot = etot + CNE[c]
    motT = 0.0
    cmax = (3 if dif == 1 else 5) + N_fin[0] + N_fin[1] + N_fin[2] + N_fin[3] + N_fin[4]
    coeurs = cmax
    jtriple = 0.0
    jinv = False
    kn = 0
    bon = False
    bossvu = False
    finvue = False
    titre = 3.0
    gel = 0.0
    qn = 0
    jtab = -1
    butz = -1.0
    robn = 0
    tcarte = temps
    for i in range(8):
        cinevue[i] = 0
    for i in range(NE):
        E_on[i] = 0
    for i in range(NB):
        B_on[i] = 0
    for i in range(NT):
        T_on[i] = 0
    for i in range(NX):
        X_on[i] = 0
    for i in range(NP):
        P_on[i] = 0
    for i in range(CEN0[c], CEN1[c]):
        ennemi(i - CEN0[c], ENG[i], ENX[i], ENZ[i])
    for i in range(CPR0[c], CPR1[c]):
        P_on[i - CPR0[c]] = 1 if PRG[i] < 3 or L_on[max(0, PRG[i] - 3)] == 0 else 0
        P_g[i - CPR0[c]] = PRG[i]
        P_x[i - CPR0[c]] = PRX[i]
        P_z[i - CPR0[c]] = PRZ[i]
    jx = CDX[c]
    jz = CDZ[c] + 4.0
    jz = max(jz, sol(jx) + 1.0)
    jvx = 0.0
    jvz = 0.0
    jsens = 1.0
    jsol = False
    jinvul = 0.0
    jchoc = 0.0
    jdort = 0.0
    jlance = 0.0
    jfroid = 0.0
    if duo:
        xd = max(16.0, jx - 34.0)
        zd = jz - 50.0 if mode == 1 else max(jz, sol(xd) + 1.0)
        echange()
        jx = xd
        jz = zd
        jvx = 0.0
        jvz = 0.0
        jsens = 1.0
        jsol = False
        jinv = False
        jinvul = 0.0
        jchoc = 0.0
        jdort = 0.0
        jlance = 0.0
        jfroid = 0.0
        jtriple = 0.0
        coeurs = cmax
        butz = -1.0
        robn = 0
        echange()
    rx = jx
    rz = jz
    jsux = jx
    jsuz = jz
    ojsux = jx
    ojsuz = jz
    ojappel = 0.0
    jappel = 0.0
    perdu = 0.0
    cx = clamp(jx + 60.0, 320.0, larg - 320.0)
    cz = 278.0 if mode == 1 else clamp(jz + 82.0, 180.0, haut - 180.0)
    if not robot:
        ecrit(c)
    fondu = 1.0
    ecran = 2
    journal("ROBOT carte", reel(c), temps)
    if CINTRO[c] >= 0:
        suite(CINTRO[c], 0)


def suite(s: int, a: int):
    plan = SU0[s]
    planfin = SU1[s]
    apres = a
    tplan = 0.0
    tenu = 0.0
    ecran = 1
    journal("ROBOT cine", reel(s), temps)
    voix(plan)


def finsuite():
    tais()
    ecran = 2
    if apres == 1:
        bon = True
        bg = CBG[carte]
        bx = CBX[carte]
        bx0 = bx
        bz = CBZ[carte]
        bvm = BOV[bg]
        bsens = 1.0
        bv = bvm
        etatb(0, 1.4)
        bn = 0
        becl = 0.0
        bfini = 0.0
        bfeu = 6 if bg == 2 else 0
        bpv = 2
        kn = 3 if bg == 4 else 0
        for k in range(3):
            Kx[k] = CBA[carte] + 130.0 + reel(k) * 190.0
            Kt[k] = 0.0
            Kr[k] = 0.0
        rx = CBE[carte] + 20.0
        rz = sol(rx) + 2.0
        musique(MUS_boss)
    if apres == 2:
        if carte == NC - 1:
            ecran = 4
            tecran = 0.0
            musique(MUS_douce)
            journal("ROBOT FIN DU JEU etoiles", reel(etoiles), temps)
        else:
            ouvre(carte + 1)
    if apres == 3:
        ecran = 3
        tecran = 0.0
        son(SON_bravo, 1.0)


def pascine(dt: float):
    tplan = tplan + dt
    tenu = tenu + dt if ts or to else 0.0
    if tenu > 1.1:
        finsuite()
        return
    if (vs or vo or vx_) and tplan > 0.25 or tplan > (0.25 if robot else PLD[plan]):
        plan = plan + 1
        tplan = 0.0
        if plan >= planfin:
            finsuite()
        else:
            voix(plan)


# ---------------------------------------------------------------- joueur
def lance():
    if predit:
        return
    # haut + cote : diagonale ; haut : vertical ; bas en l'air : diagonale vers le sol
    jvise = (0.785 if tg or td or mode == 2 else 1.571) if th else (-0.785 if tb and (not jsol or tc and (tg or td)) else 0.0)
    if tx and jfroid <= 0.0:
        for k in range(3 if jtriple > 0.0 else 1):
            ecart = 0.0 if k == 0 else (85.0 if k == 1 else -85.0)
            T_on[ti] = 1
            T_t[ti] = 0.0
            if mode == 1:
                T_x[ti] = jx + 46.0
                T_z[ti] = jz + 8.0
                T_vx[ti] = 470.0
                T_vz[ti] = ecart
            else:
                va = jvise + ecart * 0.0021
                T_x[ti] = jx + jsens * 24.0 * cos(jvise)
                T_z[ti] = jz + ((24.0 if petit(0) else 43.0) + 30.0 * sin(jvise)) * (-1.0 if jinv else 1.0)
                T_vx[ti] = cos(va) * 460.0 * jsens + jvx * 0.3 * cos(jvise)
                T_vz[ti] = sin(va) * 460.0 * (-1.0 if jinv else 1.0)
            ti = (ti + 1) % NT
        jfroid = 0.17 if mode == 1 else 0.22
        jtriple = max(0.0, jtriple - jfroid)
        jlance = 0.2 if mode == 1 else 0.26
        son(SON_bulle if CPV[carte] == S_grillon else SON_tir, 0.5)


def pasvol(dt: float):
    if cx < larg - 320.0:
        if moi == 0:
            cx = cx + CVIT[carte] * dt
        jx = jx + CVIT[carte] * dt
    k = 1.0 - puiss(0.001, dt)
    jvx = jvx + ((190.0 if td else 0.0) - (190.0 if tg else 0.0) - jvx) * k
    jvz = jvz + ((175.0 if th else 0.0) - (175.0 if tb else 0.0) - jvz) * k
    jx = clamp(jx + jvx * dt, cx - 280.0, cx + (330.0 if cx >= larg - 321.0 else 230.0))
    jz = clamp(jz + jvz * dt, cz - 150.0, cz + 118.0)
    jsens = 1.0
    if CPV[carte] == S_grillon and alea(0.0, 1.0) < dt * 9.0:
        fxn(3, jx - 48.0, jz + alea(-6.0, 6.0), -50.0, alea(20.0, 50.0), 1.0, alea(3.0, 9.0), 0, 0.0)


def rejoint():
    jx = ojx
    jz = ojz + (-34.0 if mode == 1 else 6.0)
    jvx = ojvx
    jvz = 0.0 if mode == 1 else 160.0
    jinv = ojinv
    jsol = False
    jdort = 0.0
    jinvul = 2.0
    eclat(jx, jz + 30.0, 12)
    son(SON_rebond, 0.5)


def foyer():
    # celui que la camera suit : le plus avance, ou celui qui est debout
    fcx = jx
    fcz = jz
    fcs = jsens
    fci = jinv
    if duo and ojdort <= 0.0 and (jdort > 0.0 or ((ojz > jz + 6.0) if vertical else (ojx > jx + 6.0))):
        fcx = ojx
        fcz = ojz
        fcs = ojsens
        fci = ojinv


def attend(xa: float):
    # celui qui est devant ne peut pas semer l'autre : au sol il s'arrete, en l'air il a de quoi finir son saut
    if duo and not bon and not jporte and jdort <= 0.0 and ojdort <= 0.0:
        lim = (300.0 if mode == 2 else 460.0) + (0.0 if jsol else 130.0)
        av = abs(xa - ojx)
        if abs(jx - ojx) > lim and abs(jx - ojx) > av:
            jx = xa if av > lim else ojx + signe(jx - ojx) * lim
            jvx = min(jvx, ojvx) if mode == 2 else 0.0
            ojappel = 0.5
        if vertical and jz - ojz > 230.0 and jvz > 0.0:
            jvz = 0.0
            ojappel = 0.5


def suiveur():
    # secours : si l'un est vraiment tombe hors de l'image, il retrouve l'autre
    if bon:
        jx = clamp(jx, cx - 306.0, cx + 306.0)


def secours(dt: float):
    if bon or mode == 1 or jdort > 0.0 or ojdort > 0.0 or (abs(jx - ojx) <= 700.0 and abs(jz - ojz) <= 330.0):
        perdu = 0.0
    else:
        perdu = perdu + dt
        if perdu > 1.2:
            perdu = 0.0
            foyer()
            if fcx != jx or fcz != jz:
                rejoint()
            else:
                echange()
                rejoint()
                echange()


def hauteur(x: float, z: float, inv: bool):
    # hauteur de camera voulue pour un joueur
    bzc = clamp(z + 90.0, 180.0, haut - 180.0) if vertical else clamp(z + 82.0, 180.0, max(375.0, haut - 180.0))
    if mode == 2:
        bzc = clamp(z + 55.0, CTZ[CTB0[carte] + ent(x / 832.0)] + 180.0, haut - 180.0)
    if inv:
        bzc = clamp(z - 82.0, 180.0, 375.0)


def pasjoueur(dt: float):
    jt = jt + dt
    jinvul = max(0.0, jinvul - dt)
    jfroid = jfroid - dt
    jlance = max(0.0, jlance - dt)
    jchoc = max(0.0, jchoc - dt)
    jtampon = jtampon - dt
    jappui = jappui - dt
    if jdort > 0.0:
        jdort = jdort - dt
        if jdort <= 0.0 and duo and ojdort <= 0.0:
            if ojsol or mode != 0:
                coeurs = 2 if dif == 1 else cmax
                jtriple = 0.0
                rejoint()
            else:
                jdort = 0.05
            return
        if jdort <= 0.0:
            jdort = 0.0
            if dif == 1:
                jdort = 0.001
                journal("ROBOT retour au debut du niveau", reel(CDEB[carte]), temps)
                etoiles = ebase
                ouvre(CDEB[carte])
                return
            coeurs = cmax
            jtriple = 0.0
            jinv = False
            jx = cx - 180.0 if mode == 1 else rx
            jz = 280.0 if mode == 1 else rz + 4.0
            jvx = 0.0
            jvz = 0.0
            jinvul = 2.0
            for i in range(NB):
                B_on[i] = 0
        return
    if mode == 1:
        pasvol(dt)
        lance()
        return
    s = (1.0 if td else 0.0) - (1.0 if tg else 0.0)
    v = 215.0
    if tc and jsol and mode == 0:
        if s != 0.0:
            jsens = s
        s = 0.0
    if mode == 2:
        s = 1.0
        v = (330.0 if td else (235.0 if tg else 285.0)) * CRAP[carte]
    if jchoc <= 0.0 or mode == 2:
        jvx = approche(jvx, s * v, (1700.0 if jsol else 1300.0) * dt)
        if s != 0.0:
            jsens = s
    if vs:
        jtampon = 0.12
    if jsol:
        jappui = 0.09
    if jtampon > 0.0 and jappui > 0.0:
        jvz = -592.0 if jinv else 592.0
        jsol = False
        jtampon = 0.0
        jappui = 0.0
        jtenu = True
        son(SON_saut, 0.6)
        poussiere(jx, jz, 4)
    if jtenu and not ts and jvz * (-1.0 if jinv else 1.0) > 230.0 and not robot:
        jvz = -230.0 if jinv else 230.0
    if jvz * (-1.0 if jinv else 1.0) <= 0.0 or not ts:
        jtenu = False
    nx = jx + jvx * dt
    jmur = False
    if jvx != 0.0 and not jinv and sol(nx + signe(jvx) * 11.0) > jz + 13.0:
        nx = jx
        jvx = 0.0
        jmur = True
    xa = jx
    jx = clamp(nx, CBA[carte] + 40.0 if bon and bfini <= 0.0 else 12.0, larg - 12.0)
    attend(xa)
    jporte = False
    jappel = max(0.0, jappel - dt)
    for k in range(CBB0[carte], CBB1[carte]):
        if (xa < BAX[k]) != (jx < BAX[k]):
            veut = (jx >= BAX[k]) == (BAS[k] > 0.0)
            if veut != jinv:
                jinv = veut
                jsol = False
                jvz = 260.0 if veut else -200.0
                son(SON_siffle, 0.7)
                eclat(jx, jz + (40.0 if veut else -40.0), 10)
    z0 = jz
    jvz = clamp(jvz - (-1519.0 if jinv else 1519.0) * CGRAV[carte] * dt, -720.0 * sqrt(CGRAV[carte]), 720.0 if jinv else 2000.0)
    vit = jvz
    jz = jz + jvz * dt
    s0 = sol(jx)
    pose = False
    if jinv:
        pl = plafond(jx)
        if jz >= pl:
            if not jsol and vit > 330.0:
                poussiere(jx, pl, 5)
                son(SON_pas, 0.5)
            jz = pl
            jvz = 0.0
            pose = True
    elif jvz <= 0.0:
        for p in range(CPL0[carte], CPL1[carte]):
            if jx > PLA[p] - 7.0 and jx < PLB[p] + 7.0 and not (tb and vs):
                if PLY[p] == PLZ[p]:
                    if z0 >= PLZ[p] - 14.5 and jz <= PLZ[p]:
                        s0 = max(s0, PLZ[p])
                elif jx >= PLA[p] and jx <= PLB[p]:
                    # dessus en pente : on le suit en marchant
                    hp = PLZ[p] + (PLY[p] - PLZ[p]) * (jx - PLA[p]) / (PLB[p] - PLA[p])
                    tol = 2.0 + abs(jvx) * dt * 1.6 if jsol else 0.0
                    if z0 >= hp - 1.5 - tol and jz <= hp + tol:
                        s0 = max(s0, hp)
        for k in range(CTR0[carte], CTR1[carte]):
            wt = temps * 0.9 + TRP[k]
            zt = TRZ[k] + sin(wt) * TRB[k] + 41.0
            if abs(jx - TRX[k] - sin(wt) * TRA[k]) < 66.0 and z0 >= zt - 5.0 and jz <= zt + (4.0 if jsol else 0.0):
                s0 = max(s0, zt)
                jx = jx + cos(wt) * TRA[k] * 0.9 * dt
                jporte = True
        if jz <= s0 or (jsol and jz - s0 < 9.0 + abs(jvx) * dt):
            if not jsol and vit < -330.0:
                poussiere(jx, s0, 5)
                son(SON_pas, 0.5)
            jz = s0
            jvz = 0.0
            pose = True
    else:
        if jz < s0:
            jz = s0
    jsol = pose
    for t in range(CTA0[carte], CTA1[carte]):
        if abs(jx - TAX[t]) < 36.0 and jz > TAZ[t] + 4.0 and jz < TAZ[t] + 38.0 and jvz <= 0.0:
            jz = TAZ[t] + 38.0
            jvz = 930.0
            jsol = False
            son(SON_rebond, 1.0)
            eclat(TAX[t], TAZ[t] + 34.0, 6)
    if jsol and abs(jvx) > 90.0:
        jphase = jphase + dt
        if jphase > 0.24:
            jphase = 0.0
            poussiere(jx - jsens * 10.0, jz, 1)
    lance()
    tab = ent(jz / 555.0) if vertical else ent((jx - 30.0) / 832.0)
    if jsol and tab > jtab and not bon and not jinv:
        if vertical or (abs(sol(jx - 80.0) - jz) < 60.0 and abs(sol(jx - 40.0) - jz) < 60.0 and abs(sol(jx + 40.0) - jz) < 60.0 and abs(sol(jx + 80.0) - jz) < 60.0):
            jtab = tab
            rx = jx
            rz = jz
    if duo and jsol and not jinv and not jporte and abs(sol(jx - 26.0) - jz) < 40.0 and abs(sol(jx + 26.0) - jz) < 40.0:
        jsux = jx
        jsuz = jz
    if jz < -40.0:
        jinv = False
        jx = jsux if duo else rx
        jz = (jsuz if duo else rz) + 30.0
        jinvul = 0.0
        choc(1.0)
        jvx = 0.0
        jvz = 0.0


# ---------------------------------------------------------------- ennemis
def pasennemi(i: int, dt: float):
    E_t[i] = E_t[i] + dt
    E_ec[i] = E_ec[i] - dt
    g = E_g[i]
    gk = GK[g]
    x = E_x[i]
    z = E_z[i]
    if E_do[i] > 0.0:
        E_do[i] = E_do[i] + dt
        E_vz[i] = E_vz[i] - 700.0 * dt
        x = x + E_vx[i] * dt
        z = z + E_vz[i] * dt
        if GVOLE[g] == 0 and z < sol(x):
            z = sol(x)
            E_vz[i] = 0.0
            E_vx[i] = 0.0
        E_x[i] = x
        E_z[i] = z
        if E_do[i] > 1.5:
            E_on[i] = 0
        return
    if mode == 1 and x > cx + 350.0:
        return
    if mode != 1 and (abs(x - cx) > 430.0 or abs(z - cz) > 330.0):
        return
    if x < cx - 400.0 and mode == 1:
        E_on[i] = 0
        return
    dx = jx - x
    pres = abs(dx)
    E_at[i] = E_at[i] - dt
    mort = False
    if gk == G_soldat or gk == G_crabe:
        if abs(x - E_x0[i]) > (80.0 if gk == G_soldat else 62.0):
            E_s[i] = -1.0 if x > E_x0[i] else 1.0
        nx = x + E_s[i] * (46.0 if gk == G_soldat else 74.0) * dt
        sols(x, z)
        ici = rs
        sols(nx + E_s[i] * 12.0, ici)
        if abs(rs - ici) > 14.0:
            E_s[i] = E_s[i] * -1.0
        else:
            x = nx
        z = max(ici, -50.0)
    if gk == G_voiture:
        if E_pa[i] == 0.0 and dx < 0.0 and pres < 330.0 and abs(jz - z) < 130.0:
            E_pa[i] = -1.0
            son(SON_moteur, 0.5)
        if E_pa[i] != 0.0:
            x = x - 200.0 * dt
            s = sol(x)
            if s > z + 16.0:
                mort = True
            else:
                if s < z - 14.0:
                    E_vz[i] = E_vz[i] - 1200.0 * dt
                    z = max(s, z + E_vz[i] * dt)
                else:
                    z = s
                    E_vz[i] = 0.0
            if alea(0.0, 1.0) < dt * 12.0:
                poussiere(x + 26.0, z, 1)
            if z < -55.0 or x < -60.0:
                E_on[i] = 0
    if gk == G_baril:
        if E_pa[i] == 0.0 and pres < 300.0 and abs(jz - z) < 150.0:
            E_pa[i] = signe(dx)
        if E_pa[i] != 0.0:
            x = x + E_pa[i] * 128.0 * dt
            E_ro[i] = E_ro[i] + E_pa[i] * dt * 400.0
            sols(x, z)
            if rs > z + 14.0 or x < 20.0 or x > larg - 20.0:
                mort = True
            else:
                if rs < z - 3.0:
                    E_vz[i] = E_vz[i] - 1200.0 * dt
                    z = max(rs, z + E_vz[i] * dt)
                else:
                    z = rs
                    E_vz[i] = 0.0
            if z < -55.0:
                E_on[i] = 0
    if gk == G_ours:
        E_s[i] = signe(dx)
        if E_at[i] < 0.0 and pres < 380.0:
            E_at[i] = 2.5
            E_an[i] = 0.001
        if E_an[i] > 0.0:
            E_an[i] = E_an[i] + dt
            if E_an[i] > 0.5 and E_la[i] == 0:
                E_la[i] = 1
                bk = bi
                balle(0, x + E_s[i] * 26.0, z + 12.0, E_s[i] * 165.0, 0.0, 0.0)
                B_s[bk] = GB[g]
                son(SON_boule, 0.5)
            if E_an[i] > 1.1:
                E_an[i] = 0.0
                E_la[i] = 0
    if gk == G_lapin:
        E_s[i] = signe(dx)
        if E_at[i] < 0.0 and pres < 360.0:
            E_at[i] = 1.7
            balle(1, x + E_s[i] * 20.0, z + 46.0, E_s[i] * 105.0, 0.0, 0.0)
            son(SON_note, 0.4)
    if gk == G_mouette:
        if E_an[i] > 0.0:
            E_an[i] = E_an[i] + dt
            x = x + E_s[i] * 150.0 * dt
            z = E_z0[i] - sin(min(1.0, E_an[i] / 1.5) * 3.14159) * E_ro[i]
            if E_an[i] > 1.5:
                E_an[i] = 0.0
                E_at[i] = 1.6
        else:
            E_s[i] = signe(dx)
            z = E_z0[i] + sin(E_t[i] * 3.0) * 7.0
            x = x + (-40.0 if mode == 2 else E_s[i] * 18.0) * dt
            if E_at[i] < 0.0 and pres < 190.0:
                E_an[i] = 0.001
                E_ro[i] = clamp(z - jz - 34.0, 0.0, 190.0)
                son(SON_mouette, 0.4)
    if gk == G_avion:
        x = x - 78.0 * dt
        z = E_z0[i] + sin(E_t[i] * 2.4) * 26.0
        if E_at[i] < 0.0 and dx < -60.0:
            E_at[i] = 2.6
            balle(0, x - 20.0, z, -120.0, 40.0, 260.0)
    if gk == G_ballon:
        x = x - 8.0 * dt
        z = E_z0[i] + sin(E_t[i] * 1.1) * 34.0
        if E_at[i] < 0.0:
            E_at[i] = 2.3
            balle(2, x, z, -30.0, 60.0, 300.0)
    if gk == G_meduse:
        x = x - 9.0 * dt
        z = E_z0[i] + sin(E_t[i] * 1.5) * 38.0
    if gk == G_poisson:
        x = x - 92.0 * dt
        z = E_z0[i] + sin(E_t[i] * 2.0) * 18.0
    if gk == K_haut:
        if abs(x - E_x0[i]) > 70.0:
            E_s[i] = -1.0 if x > E_x0[i] else 1.0
        x = x + E_s[i] * 78.0 * dt
        z = plafond(x) - 19.0
    if gk == K_saute:
        sols(x, z)
        E_vz[i] = E_vz[i] - 1100.0 * dt
        z = z + E_vz[i] * dt
        if z <= rs:
            z = rs
            E_vz[i] = 0.0
            if E_at[i] < 0.0:
                E_at[i] = alea(0.95, 1.4)
                E_vz[i] = 330.0
                E_s[i] = signe(dx) if pres < 240.0 else (-1.0 if x > E_x0[i] else 1.0)
        else:
            nx = x + E_s[i] * 72.0 * dt
            if abs(nx - E_x0[i]) < 120.0 and abs(sol(nx + E_s[i] * 14.0) - sol(x)) < 16.0:
                x = nx
    if gk == K_tombe:
        if E_pa[i] == 0.0 and pres < 74.0 and jz < z:
            E_pa[i] = 0.001
            son(SON_siffle, 0.3)
        if E_pa[i] > 0.0:
            E_pa[i] = E_pa[i] + dt
            if E_pa[i] < 0.4:
                x = E_x0[i] + sin(E_pa[i] * 70.0) * 2.0
            else:
                E_vz[i] = E_vz[i] - 900.0 * dt
                z = z + E_vz[i] * dt
                if z < max(-50.0, sol(x)) + 22.0:
                    eclat(x, z - 10.0, 8)
                    son(SON_choc, 0.5)
                    E_on[i] = 0
                    return
    E_x[i] = x
    E_z[i] = z
    if mort:
        blesse(i, 9, 1.0)
        return
    contact(i)
    if duo and abs(ojx - x) < 100.0:
        echange()
        contact(i)
        echange()


def contact(i: int):
    if E_do[i] > 0.0 or E_on[i] == 0:
        return
    g = E_g[i]
    x = E_x[i]
    m = E_z[i] if GVOLE[g] == 1 else E_z[i] + GH[g] * 0.5
    if jdort <= 0.0 and touche(x, m, GL[g] * 0.8, GH[g] * 0.42):
        if mode != 1 and GFIXE[g] == 0 and not jinv and jvz < -40.0 and jz > m + GH[g] * 0.08:
            jvz = 430.0
            jsol = False
            blesse(i, 3, jsens)
            son(SON_rebond, 0.7)
        else:
            choc(-1.0 if jx < x else 1.0)


# ---------------------------------------------------------------- boss : 0 dino, 1 grand klaxon, 2 artichaut, 3 biff, 4 grincheux
# Chacun a sa regle : l'attirer pour qu'il se coince ; viser quand il aspire ; l'effeuiller ; corrida ; faire sonner les cloches.
def etatb(e: int, d: float):
    be = e
    bte = d
    bt = 0.0
    bfait = 0


def vent(v: float, dt: float):
    if jdort <= 0.0:
        jx = clamp(jx + v * dt * (1.0 if jsol else 1.25), CBA[carte] + 40.0, larg - 12.0)
    if duo and ojdort <= 0.0:
        ojx = clamp(ojx + v * dt * (1.0 if ojsol else 1.25), CBA[carte] + 40.0, larg - 12.0)
    if alea(0.0, 1.0) < dt * 40.0:
        fxn(0, bx - (alea(140.0, 420.0) if v > 0.0 else alea(90.0, 160.0)), bz + alea(20.0, 150.0), v * 3.0, 60.0, 0.5, 2.0, 0, 0.0)


def pasboss(dt: float):
    becl = becl - dt
    bt = bt + dt
    bte = bte - dt
    if bfini > 0.0:
        bfini = bfini + dt
        secousse = 0.1
        if alea(0.0, 1.0) < dt * 16.0:
            eclat(bx + alea(-80.0, 80.0), bz + alea(20.0, 170.0), 7)
            poussiere(bx + alea(-80.0, 80.0), bz + alea(0.0, 120.0), 4)
            son(SON_pouf, 0.5)
        if bfini > 2.6:
            bon = False
            journal("ROBOT boss vaincu", reel(coeurs), temps)
            suite(CBS[carte], 3 if CFB[carte] >= 0 else 2)
        return
    rage = bv < bvm * 0.5
    if bg == 0:
        bossdino(rage, dt)
    elif bg == 1:
        bossklaxon(rage, dt)
    elif bg == 2:
        bossartichaut(rage, dt)
    elif bg == 3:
        bossbiff(rage, dt)
    else:
        bossgrincheux(rage, dt)


def contactboss():
    if jdort > 0.0:
        return
    if bg == 0 and be == E_MORD and bt > 0.26 and touche(bx - 150.0, bz + 62.0, 78.0, 40.0):
        choc(-1.0)
    if bg == 3 and be != E_SONNE and touche(bx, bz + 34.0, 28.0, 28.0):
        choc(-1.0 if jx < bx else 1.0)
    if bg != 3 and not (bg == 4 and be == E_SONNE):
        if touche(bx + 6.0, bz + (70.0 if bg == 0 else 48.0), 59.0 if bg == 0 else (42.0 if bg == 4 else 62.0), 66.0 if bg == 0 else 45.0):
            choc(-1.0)
            if bg == 1 and be == E_ASPIRE:
                jx = jx - 40.0


def bossdino(rage: bool, dt: float):
    if be == E_ATT and bte < 0.0:
        bn = bn + 1
        if bx - jx < 335.0 and bn % 3 != 0:
            etatb(E_ANN, 0.42 if rage else 0.6)
        else:
            etatb(E_QUEUE, 1.5 if rage else 1.0)
    elif be == E_ANN and bte < 0.0:
        etatb(E_MORD, 0.55)
        son(SON_rugit, 1.0)
        secousse = 0.3
    elif be == E_MORD:
        if bte < 0.0:
            etatb(E_COINCE, 1.5 if rage else 2.1)
            son(SON_choc, 1.0)
            secousse = 0.3
            poussiere(bx - 160.0, bz, 8)
    elif be == E_QUEUE:
        if bfait < (2 if rage else 1) and bt > 0.3 + reel(bfait) * 0.62:
            balle(5, bx - 90.0, bz + 13.0, -270.0 if rage else -220.0, 0.0, 0.0)
            bfait = bfait + 1
            secousse = 0.25
            son(SON_choc, 0.8)
            poussiere(bx - 90.0, bz, 8)
        if bte < 0.0:
            etatb(E_ATT, 0.7)
    elif be == E_COINCE and bte < 0.0:
        etatb(E_ATT, 0.5 if rage else 0.9)


def bossklaxon(rage: bool, dt: float):
    if be == E_ATT and bte < 0.0:
        bn = bn + 1
        if bn % 2 == 1:
            etatb(E_SOUFFLE, 2.6 if rage else 2.0)
        else:
            etatb(E_ASPIRE, 2.7)
        son(SON_klaxon, 0.7)
    elif be == E_ASPIRE:
        vent(150.0 if rage else 112.0, dt)
        if bte < 0.0:
            etatb(E_ATT, 0.45)
    elif be == E_SOUFFLE:
        vent(-120.0 if rage else -85.0, dt)
        if bfait < (4 if rage else 3) and bt > 0.3 + reel(bfait) * 0.56:
            balle(3, bx - 120.0, bz + (96.0 if (bn + bfait) % 2 == 1 else 26.0), -215.0, 0.0, 0.0)
            bfait = bfait + 1
            secousse = 0.18
            son(SON_klaxon, 0.7)
        if bte < 0.0:
            etatb(E_ATT, 0.8)


def bossartichaut(rage: bool, dt: float):
    bx = bx0 + sin(temps * 0.5) * 30.0
    if be == E_COEUR:
        if bte < 0.0:
            bfeu = 6
            bpv = 2
            etatb(E_ATT, 0.8)
            eclat(bx, bz + 100.0, 14)
            son(SON_siffle, 0.7)
    elif bfeu <= 0:
        etatb(E_COEUR, 2.8 if rage else 3.6)
        son(SON_coeur, 1.0)
    elif be == E_ATT and bte < 0.0:
        bn = bn + 1
        etatb(E_ANN, 0.55)
    elif be == E_ANN and bte < 0.0:
        etatb(E_TIR, 1.1)
        son(SON_atchoum, 0.8)
        secousse = 0.2
    elif be == E_TIR:
        if bfait == 0:
            bfait = 1
            for i in range(5 if rage else 4):
                bk = bi
                balle(2, bx - 70.0, bz + 120.0, -110.0 - reel(i) * 62.0, 170.0 - reel(i) * 14.0, 430.0)
                B_s[bk] = S_petitpois
        if bte < 0.0:
            etatb(E_ATT, 0.9 if rage else 1.5)


def bossbiff(rage: bool, dt: float):
    ar = CBA[carte]
    if be == E_ATT and bte < 0.0:
        bn = bn + 1
        bfeinte = rage and bn % 2 == 0
        bsens = 1.0 if jx < bx else -1.0
        etatb(E_ANN, 0.45 if rage else 0.7)
    elif be == E_ANN and bte < 0.0:
        etatb(E_CHARGE, 9.0)
        son(SON_moteur, 0.8)
    elif be == E_CHARGE:
        bx = bx - bsens * (410.0 if rage else 340.0) * dt
        if alea(0.0, 1.0) < dt * 20.0:
            poussiere(bx + 30.0 * bsens, bz, 2)
        if bfeinte and abs(bx - jx) < 150.0:
            bfeinte = False
            etatb(E_FREINE, 0.5)
            poussiere(bx, bz, 8)
            son(SON_pas, 1.0)
        elif bx < ar + 90.0 or bx > ar + 760.0:
            bx = clamp(bx, ar + 90.0, ar + 760.0)
            secousse = 0.35
            son(SON_choc, 1.0)
            eclat(bx - 40.0 * bsens, bz + 50.0, 10)
            etatb(E_SONNE, 1.5 if rage else 2.2)
    elif be == E_FREINE and bte < 0.0:
        bsens = 1.0 if jx < bx else -1.0
        etatb(E_CHARGE, 9.0)
    elif be == E_SONNE and bte < 0.0:
        etatb(E_ATT, 0.5)


def bossgrincheux(rage: bool, dt: float):
    for k in range(kn):
        Kt[k] = max(0.0, Kt[k] - dt)
        Kr[k] = max(0.0, Kr[k] - dt)
        if Kt[k] > 0.0 and be != E_SONNE and abs(Kx[k] - bx) < 200.0:
            Kt[k] = 0.6
            etatb(E_SONNE, 2.1 if rage else 2.8)
            secousse = 0.3
            journal("ROBOT cloche", bx, temps)
            for i in range(NB):
                if B_s[i] == S_chaussebal:
                    B_on[i] = 0
    if be != E_SONNE and be != E_PIED:
        pasb = (58.0 if rage else 40.0) * dt
        bx = approche(bx, clamp(jx + 95.0, CBA[carte] + 150.0, bx0), pasb)
    if be == E_SONNE:
        if bte < 0.0:
            etatb(E_ATT, 0.6)
    elif be == E_ATT and bte < 0.0:
        bn = bn + 1
        etatb(E_ANN, 0.5)
    elif be == E_ANN and bte < 0.0:
        if bn % 3 == 0:
            etatb(E_PIED, 2.0)
            secousse = 0.4
            son(SON_rugit, 0.8)
        else:
            etatb(E_TIR, 1.2)
    elif be == E_TIR:
        if bfait < (2 if rage else 1) and bt > 0.25 + reel(bfait) * 0.5:
            bk = bi
            balle(2, bx - 60.0, bz + 96.0, clamp(bx - 60.0 - jx, 60.0, 620.0) / -1.15 + alea(-20.0, 20.0), 205.0, 520.0)
            B_s[bk] = S_chaussebal
            bfait = bfait + 1
            son(SON_tir, 0.6)
        if bte < 0.0:
            etatb(E_ATT, 0.9 if rage else 1.5)
    elif be == E_PIED:
        if bfait < (4 if rage else 2) and bt > 0.2 + reel(bfait) * 0.34:
            bk = bi
            balle(2, jx + alea(-60.0, 60.0), bz + 330.0, 0.0, 0.0, 430.0)
            B_s[bk] = S_glacon
            bfait = bfait + 1
            son(SON_siffle, 0.3)
        if bte < 0.0:
            etatb(E_ATT, 1.0)


def blesseboss(x: float, z: float):
    if bg == 2 and bfeu > 0:
        becl = 0.06
        son(SON_touche, 0.5)
        bpv = bpv - 1
        if bpv <= 0:
            bpv = 2
            bfeu = bfeu - 1
            balle(4, bx - 60.0, bz + (34.0 if bfeu % 2 == 1 else 88.0), -300.0, 0.0, 0.0)
            son(SON_siffle, 0.5)
            eclat(x, z, 6)
        return
    if not ((bg == 0 and be == E_COINCE) or (bg == 1 and be == E_ASPIRE) or (bg == 2 and be == E_COEUR) or (bg == 3 and be == E_SONNE) or bg == 4):
        son(SON_pas, 0.5)
        return
    # la fourrure du Grincheux amortit les tirs, sauf quand une cloche l'etourdit
    bv = bv - (0.25 if bg == 4 and be != E_SONNE else 1.0)
    becl = 0.08
    son(SON_touche, 0.5)
    if bv <= 0.0:
        bfini = 0.001
        for i in range(NE):
            if E_on[i] == 1 and E_do[i] <= 0.0:
                blesse(i, 99, 1.0)
        for i in range(NB):
            B_on[i] = 0
        gel = 0.2
        secousse = 0.5
        musique(-1)
        journal("ROBOT boss au tapis", bx, temps)

# ---------------------------------------------------------------- projectiles
def pastir(i: int, dt: float):
    T_t[i] = T_t[i] + dt
    x = T_x[i] + T_vx[i] * dt
    z = T_z[i] + T_vz[i] * dt
    T_x[i] = x
    T_z[i] = z
    fini = T_t[i] > 1.0
    if alea(0.0, 1.0) < dt * 26.0:
        fxn(0, x, z, 0.0, 0.0, 0.25, 1.0, 0, 0.0)
    for e in range(NE):
        if not fini and E_on[e] == 1 and E_do[e] <= 0.0:
            g = E_g[e]
            if abs(x - E_x[e]) < GL[g] + 8.0 and abs(z - (E_z[e] if GVOLE[g] == 1 else E_z[e] + GH[g] * 0.5)) < GH[g] * 0.5 + 8.0:
                blesse(e, 1, signe(T_vx[i]))
                eclat(x, z, 4)
                fini = True
    if not fini and bon and bfini <= 0.0:
        for k in range(kn):
            if not fini and Kr[k] <= 0.0 and abs(x - Kx[k]) < 24.0 and abs(z - bz - 212.0) < 26.0:
                Kt[k] = 1.2
                Kr[k] = 4.5
                son(SON_coeur, 1.0)
                eclat(Kx[k], bz + 212.0, 10)
                fini = True
    if not fini and bon and bfini <= 0.0 and ((x > bx - 182.0 and x < bx + 80.0 and z < bz + 175.0) if bg == 0 and be == E_COINCE else (x > bx + BOX0[bg] and x < bx + BOX1[bg] and z > bz - 4.0 and z < bz + BOXH[bg])):
        blesseboss(x, z)
        eclat(x, z, 5)
        fini = True
    if not fini:
        for b in range(NB):
            if B_on[b] == 1 and B_g[b] != 3 and B_g[b] != 5 and abs(B_x[b] - x) < 14.0 and abs(B_z[b] - z) < 14.0 and not fini:
                B_on[b] = 0
                eclat(x, z, 5)
                fini = True
    if not fini and mode != 1 and z < sol(x) - 2.0:
        eclat(x, z, 3)
        fini = True
    if fini:
        T_on[i] = 0


def pasballe(i: int, dt: float):
    B_t[i] = B_t[i] + dt
    g = B_g[i]
    x = B_x[i] + B_vx[i] * dt
    z = B_z[i]
    fini = B_t[i] > 4.0
    if g == 1:
        z = B_z0[i] + sin(B_t[i] * 5.0) * 20.0
    elif g == 4:
        B_vx[i] = B_vx[i] + 230.0 * dt
        z = z + sin(B_t[i] * 6.0) * 22.0 * dt
        if bon and B_vx[i] > 0.0 and x > bx - 40.0:
            fini = True
    elif B_p[i] > 0.0:
        B_vz[i] = B_vz[i] - B_p[i] * dt
        z = z + B_vz[i] * dt
        if mode != 1 and z < sol(x) + 12.0:
            eclat(x, z, 7)
            poussiere(x, z, 4)
            son(SON_choc, 0.5)
            fini = True
        if z < -40.0:
            fini = True
    elif g == 0:
        sols(x, z - 12.0)
        if rs > z + 8.0:
            eclat(x, z, 4)
            fini = True
        elif rs < z - 13.0:
            B_vz[i] = B_vz[i] - 900.0 * dt
            z = max(rs + 12.0, z + B_vz[i] * dt)
        else:
            z = rs + 12.0
            B_vz[i] = 0.0
    B_x[i] = x
    B_z[i] = z
    for k in range(2 if duo else 1):
        if k == 1:
            echange()
        if not fini and jdort <= 0.0 and jinvul <= 0.0 and touche(x, z, 13.0 if g == 2 or g == 5 else 9.0, 22.0 if g == 3 else (13.0 if g == 2 else (11.0 if g == 5 else 9.0))):
            choc(signe(B_vx[i]))
            if g != 3 and g != 5:
                fini = True
        if k == 1:
            echange()
    if fini or z < -60.0:
        B_on[i] = 0


# ---------------------------------------------------------------- un pas de jeu (1/60 s)
def bne():
    return etoiles - ebase


def bdur():
    return clamp(reel(etoiles - ebase) * 0.02, 0.5, 2.2)


def blet():
    return 1.2 + bdur()


def bvie():
    return 2.19 + bdur()


def bfin():
    return 2.69 + bdur()


def seuil(k: int):
    return 0.01 if k == 0 else (0.5 if k == 1 else 0.8)


def bgde(k: int):
    # instant ou la grande etoile k s'allume, 999 : jamais
    return 0.7 + bdur() * seuil(k) * reel(etot) / max(1.0, reel(bne())) if reel(bne()) >= seuil(k) * reel(etot) and bne() > 0 else 999.0


def pop(t: float):
    return 0.0 if t <= 0.0 else (1.6 - 2.4 * t if t < 0.25 else 1.0)


def complet():
    return L_on[0] + L_on[1] + L_on[2] + L_on[3] + L_on[4] + L_on[5] == 6


def bilansons():
    if tecran < 0.3:
        tic0 = 0
        tic1 = 0
        tic2 = 0
    n = ent(reel(bne()) * clamp((tecran - 0.7) / bdur(), 0.0, 1.0))
    if n > tic0 + 2 or (n == bne() and n > tic0):
        tic0 = n
        son(SON_etoile, 0.25)
    g = 0
    for k in range(3):
        if tecran > bgde(k):
            g = g + 1
    if g > tic1:
        tic1 = g
        son(SON_coeur, 0.8)
    l = 0
    for k in range(6):
        if L_on[k] == 1 and tecran > blet() + reel(k) * 0.14:
            l = l + 1
    if complet() and tecran > bvie():
        l = 7
    if l > tic2:
        tic2 = l
        if l == 7:
            son(SON_bravo, 0.8)
        else:
            son(SON_pas, 1.0)


def pas(dt: float):
    temps = temps + dt
    fondu = max(0.0, fondu - dt * 2.4)
    tecran = tecran + dt
    if ecran == 0:
        if robot:
            if tecran > 0.5 and (lpair or not lessai):
                etoiles = 0
                ouvre(carte0 if carte0 > 0 else 0)
        else:
            pasmenu()
        return
    if ecran == 4:
        if (vo or vs or vx_) and not robot:
            if tecran > 2.0 and tecran < 12.0:
                tecran = 12.0
            elif tecran > 14.0:
                aumenu()
        return
    if ecran == 1:
        pascine(dt)
        return
    if ecran == 3:
        bilansons()
        ok = vo or vs or vx_
        if ok and tecran < bfin():
            tecran = bfin()
        elif ok or tecran > bfin() + (0.5 if robot else 9.0):
            if carte == NC - 1:
                ecran = 4
                tecran = 0.0
                musique(MUS_douce)
                journal("ROBOT FIN DU JEU etoiles", reel(etoiles), temps)
            else:
                ouvre(carte + 1)
        return
    if vp:
        pause = not pause
        sel = 0
        vp = False
        return
    if pause:
        pasmenu()
        return
    if gel > 0.0:
        gel = gel - dt
        return
    secousse = max(0.0, secousse - dt)
    titre = max(0.0, titre - dt)
    pasjoueur(dt)
    if duo:
        echange()
        pasjoueur(dt)
        if moi == 1:
            suiveur()
            echange()
            suiveur()
            secours(dt)
    for i in range(NT):
        if T_on[i] == 1:
            pastir(i, dt)
    for i in range(NB):
        if B_on[i] == 1:
            pasballe(i, dt)
    for i in range(NE):
        if E_on[i] == 1:
            # il vise le plus proche
            if duo and ojdort <= 0.0 and (jdort > 0.0 or abs(ojx - E_x[i]) < abs(jx - E_x[i])):
                echange()
            pasennemi(i, dt)
            if moi == 1:
                echange()
    if bon:
        if be == 0 and bte < dt:
            bci = bn % 2
        if duo and ojdort <= 0.0 and (jdort > 0.0 or bci == 1):
            echange()
        pasboss(dt)
        if moi == 1:
            echange()
        if bon and bfini <= 0.0:
            contactboss()
            if duo:
                echange()
                contactboss()
                echange()
    ramasse()
    if duo:
        echange()
        ramasse()
        echange()
    pasfx(dt)


def lettre(k: int):
    L_on[k] = 1
    son(SON_etoile, 1.0)
    if not robot:
        drapeau(k, 1)
    if L_on[0] + L_on[1] + L_on[2] + L_on[3] + L_on[4] + L_on[5] == 6:
        n = CNIV[carte]
        if N_fin[n] == 0:
            N_fin[n] = 1
            cmax = cmax + 1
            coeurs = coeurs + 1
            ocoeurs = ocoeurs + 1
            if not robot:
                drapeau(10 + n, 1)
        else:
            coeurs = cmax
        motT = 3.0
        son(SON_bravo, 0.8)
        journal("ROBOT mot complet, vies", reel(cmax), temps)


def ramasse():
    if moi == 0:
        ttps = ttps + 1.0 / 60.0
        motT = max(0.0, motT - 1.0 / 60.0)
    for i in range(NP):
        if P_on[i] == 1 and jdort <= 0.0 and touche(P_x[i], P_z[i], 12.0, 12.0):
            P_on[i] = 0
            eclat(P_x[i], P_z[i], 6)
            if P_g[i] == 0:
                etoiles = etoiles + 1
                son(SON_etoile, 0.5)
            elif P_g[i] >= 3:
                eclat(P_x[i], P_z[i], 10)
                lettre(P_g[i] - 3)
            elif P_g[i] == 2:
                jtriple = 12.0
                eclat(P_x[i], P_z[i], 8)
                son(SON_coeur, 1.0)
            else:
                coeurs = min(cmax, coeurs + 2)
                son(SON_coeur, 1.0)


def pasparts(dt: float):
    for i in range(NX):
        if X_on[i] == 1:
            X_t[i] = X_t[i] + dt
            if X_t[i] > 0.0:
                X_x[i] = X_x[i] + X_vx[i] * dt
                X_z[i] = X_z[i] + X_vz[i] * dt
                if X_g[i] == 0:
                    X_vz[i] = X_vz[i] - 330.0 * dt
                if X_t[i] > X_d[i]:
                    X_on[i] = 0


def traine():
    Q_x[qi] = jx
    Q_z[qi] = jz
    Q_s[qi] = jsens
    Q_v[qi] = abs(jvx)
    qi = (qi + 1) % 34
    qn = min(34, qn + 1)


def pasfx(dt: float):
    pasparts(dt)
    foyer()
    if mode != 1:
        deux = duo and jdort <= 0.0 and ojdort <= 0.0
        but = clamp((((jx + ojx) * 0.5 if deux else fcx) + bx) * 0.5 + 20.0, CBA[carte] + 320.0, CBA[carte] + 512.0) if bon else ((jx + ojx) * 0.5 + (100.0 if mode == 2 else 0.0)) if deux else fcx + (150.0 if mode == 2 else (60.0 if fcs > 0.0 else 12.0))
        cx = cx + (but - cx) * (1.0 - puiss(0.004, dt))
        if not deux and not bon:
            cx = clamp(cx, fcx - 250.0, fcx + 250.0)
        cx = clamp(cx, 320.0, larg - 320.0)
        if deux:
            hauteur(ojx, ojz, ojinv)
            bz1 = bzc
            hauteur(jx, jz, jinv)
            bz1 = (bz1 + bzc) * 0.5 - (min(54.0, abs(jz - ojz) * 0.25) if vertical else 0.0)
        else:
            hauteur(fcx, fcz, fci)
            bz1 = bzc
        if bon:
            bz1 = min(bz1, bz + 140.0)
        cz = cz + (bz1 - cz) * (1.0 - puiss(0.007, dt))
    traine()
    declenche()
    if duo and ecran == 2:
        echange()
        declenche()
        echange()


def aumenu():
    pause = False
    bon = False
    tais()
    ecran = 0
    tecran = 0.0
    sel = 0
    fondu = 1.0
    musique(MUS_boutique)


def faitmenu():
    # codes : 9 un ou deux joueurs, 0 continuer, 1 nouvelle partie, 2 niveau, 3 difficulte, 4 son, 5 quitter, 6 reprendre, 7 recommencer le niveau, 8 retour au menu
    # en ligne : 10 ouvrir le panneau, 11 l'hote prepare la partie, 12 quitter la partie en ligne, 13 reprendre (demande a l'hote)
    mn = 0
    if lien == 2:
        M_e[0] = 13 if pause else 11
        M_e[1] = 12
        mn = 2
        if pause:
            M_e[1] = 14
            M_e[2] = 15
            M_e[3] = 12
            mn = 4
    elif pause:
        M_e[0] = 6
        M_e[1] = 7
        M_e[2] = 14
        M_e[3] = 15
        M_e[4] = 8
        mn = 5
    else:
        if sauve > 0:
            M_e[0] = 0
            mn = 1
        for k in range(7):
            if ORDRE[k] >= 0:
                M_e[mn] = ORDRE[k]
                mn = mn + 1


def neuve():
    # nouvelle partie : plus de lettres ni de vies gagnees
    etoiles = 0
    ebase = 0
    for i in range(6):
        L_on[i] = 0
        drapeau(i, 0)
    for i in range(5):
        N_fin[i] = 0
        drapeau(10 + i, 0)


def regle(c: int, h: float):
    # un cran de volume ; la valeur est gardee d'une partie a l'autre
    vn = volm if c == 14 else volv
    k = 20 if c == 14 else 40
    if not muet:
        drapeau(k + ent(vn), 0)
        vn = clamp(vn + h, 0.0, 10.0) if h != 0.0 else (0.0 if vn > 9.5 else vn + 1.0)
        drapeau(k + ent(vn), 1)
        if c == 14:
            volm = vn
        else:
            volv = vn
    muet = False
    volume()


def choisit(c: int, h: float):
    if c == 14 or c == 15:
        regle(c, h)
    if c == 0:
        etoiles = 0
        ebase = 0
        etot = 0
        ttps = 0.0
        ouvre(CDEB[sauve] if dif == 1 else sauve)
    if c == 1:
        neuve()
        ouvre(0)
    if c == 2:
        if h != 0.0:
            niv = (niv + ent(h) + NNIV) % NNIV
        else:
            neuve()
            ouvre(NIVC[niv])
    if c == 9 and lien == 0:
        duo = not duo
    if c == 10:
        pont()
    if c == 12:
        raccroche()
    if c == 13:
        Mq[7] = 1
    if c == 3:
        dif = 1 - dif
        ecritdif(dif)
    if c == 4:
        muet = not muet
        volume()
    if c == 5:
        quitte()
    if c == 6:
        pause = False
    if c == 7:
        pause = False
        etoiles = ebase
        ouvre(CDEB[carte])
    if c == 8:
        aumenu()


def pasmenu():
    faitmenu()
    v = (1.0 if tb else 0.0) - (1.0 if th else 0.0)
    h = (1.0 if td else 0.0) - (1.0 if tg else 0.0)
    sel = min(sel, mn - 1)
    if v != 0.0 and v != menuv:
        sel = (sel + ent(v) + mn) % mn
        son(SON_pas, 1.0)
    menuv = v
    neuf = h != 0.0 and h != menuh
    menuh = h
    c = M_e[sel]
    if vo or vs:
        vs = False
        vo = False
        son(SON_etoile, 0.8)
        choisit(c, 0.0)
    elif neuf and (c == 2 or c == 3 or c == 4 or c == 9 or c == 14 or c == 15):
        son(SON_pas, 1.0)
        choisit(c, h)


def declenche():
    if ecran != 2:
        return
    fait = False
    for k in range(CCI0[carte], CCI1[carte]):
        if not fait and jx > CIX[k] and jsol and cinevue[k - CCI0[carte]] == 0:
            cinevue[k - CCI0[carte]] = 1
            fait = True
            suite(CIS[k], 0)
    if not fait and CBG[carte] >= 0 and not bossvu and jx > CBE[carte] and jsol:
        bossvu = True
        fait = True
        suite(CBV[carte], 1)
    if not fait and CBG[carte] < 0 and not finvue and jx > CFX[carte] and jz > CFZ[carte] - 4.0 and (mode == 1 or jsol):
        finvue = True
        journal("ROBOT fin de carte", reel(carte), temps - tcarte)
        suite(CFS[carte], 3 if CFB[carte] >= 0 and carte != NC - 1 else 2)


# ---------------------------------------------------------------- robot d'essai
def pilote():
    tg = False
    td = False
    th = False
    tb = False
    to = False
    veut = False
    tx = True
    if ecran != 2:
        ts = False
        return
    if mode == 1:
        but = 280.0
        proche = 9999.0
        for i in range(NE):
            if E_on[i] == 1 and E_do[i] <= 0.0 and E_x[i] > jx - 20.0 and E_x[i] < jx + 130.0 and E_x[i] < proche:
                proche = E_x[i]
                but = jz - 60.0 if E_z[i] > jz else jz + 60.0
        th = but > jz + 8.0
        tb = but < jz - 8.0
        td = cx >= larg - 321.0
        ts = False
        return
    if vertical:
        if jsol or butz < 0.0:
            butz = 99999.0
            for p in range(CPL0[carte], CPL1[carte]):
                if PLZ[p] > jz + 20.0 and PLZ[p] < butz:
                    butz = PLZ[p]
                    butx0 = PLA[p]
                    butx1 = PLB[p]
        if jz > CFZ[carte] - 6.0 or butz > 9999.0:
            td = jx < CFX[carte] + 8.0
        else:
            a = clamp(jx, butx0 + 24.0, butx1 - 24.0)
            if jsol:
                i0 = 0.0
                i1 = 832.0
                for p in range(CPL0[carte], CPL1[carte]):
                    if abs(PLZ[p] - jz) < 5.0 and jx > PLA[p] - 7.0 and jx < PLB[p] + 7.0:
                        i0 = PLA[p]
                        i1 = PLB[p]
                bord = clamp(a, i0 + 6.0, i1 - 6.0)
                td = bord > jx + 8.0
                tg = bord < jx - 8.0
                veut = abs(jx - bord) < 12.0
            else:
                td = a > jx + 4.0
                tg = a < jx - 4.0
    else:
        td = True
        danger = False
        for i in range(NE):
            if E_on[i] == 1 and E_do[i] <= 0.0 and GK[E_g[i]] != G_mouette and E_x[i] > jx and E_x[i] < jx + 74.0 and abs(E_z[i] - jz) < 60.0:
                danger = True
        for i in range(NB):
            if B_on[i] == 1 and B_x[i] > jx - 10.0 and B_x[i] < jx + 80.0 and abs(B_z[i] - jz) < 60.0:
                danger = True
        if bon:
            robotboss()
            return
        else:
            if CGRAV[carte] < 1.0 and not jsol and sol(jx) < -50.0:
                for p in range(CPL0[carte], CPL1[carte]):
                    if jx > PLA[p] + 8.0 and jx < PLB[p] - 8.0 and PLZ[p] < jz + 5.0:
                        td = False
            sols(jx + 34.0, jz)
            for p in range(CPL0[carte], CPL1[carte]):
                if jx + 34.0 > PLA[p] and jx + 34.0 < PLB[p] and PLZ[p] < jz + 13.0 and PLZ[p] > jz - 60.0:
                    rs = max(rs, PLZ[p])
            veut = danger or jmur or (not jinv and (rs < -20.0 or sol(jx + 24.0) > jz + 13.0))
            robn = robn + 1
            if abs(jx - robx) > 30.0:
                robx = jx
                robn = 0
            if robn > 150:
                veut = True
            if robn > 420:
                td = False
                tg = True
                if robn > 500:
                    robn = 0
                    journal("ROBOT BLOQUE", jx, jz)
    ts = (veut and (not as_ or not jsol)) or (not jsol and jvz > 0.0 and as_)


def robotboss():
    d = bx - (285.0 if bg == 0 else 260.0)
    veut = False
    cube = 0.0
    for i in range(NB):
        if B_on[i] == 1 and abs(B_x[i] - jx) < (60.0 if B_g[i] == 2 else 92.0) and (B_g[i] == 2 or B_z[i] < jz + 60.0):
            if B_g[i] == 2:
                cube = signe(B_x[i] - jx)
            else:
                veut = True
    if bg == 3:
        d = CBA[carte] + 400.0
        if be == E_SONNE:
            d = bx + (-110.0 if jx < bx else 110.0)
            if abs(jx - d) < 40.0 and (jx < bx) != (jsens > 0.0):
                d = bx
    if bg == 4:
        d = bx - 130.0
        if be != E_SONNE:
            pire = 9999.0
            for k in range(kn):
                if Kr[k] <= 0.0 and Kx[k] < bx + 60.0 and abs(Kx[k] - bx) < pire:
                    pire = abs(Kx[k] - bx)
                    d = Kx[k]
                    th = True
            if th:
                tx = pire < 190.0
    td = jx < d - 10.0
    tg = jx > d + 10.0
    if th and abs(jx - d) < 22.0:
        td = False
        tg = False
    if bx > jx and jsens < 0.0 and not tg and not th:
        td = True
    if cube != 0.0:
        tg = cube > 0.0
        td = not tg
        veut = False
    if bg == 3 and be == E_CHARGE and abs(bx - jx) < 130.0:
        td = bsens > 0.0
        tg = not td
        veut = True
    ts = (veut and (not as_ or not jsol)) or (not jsol and jvz > 0.0 and as_)


# ---------------------------------------------------------------- dessin
def px(x):
    return x - cx + 320.0


def py(z):
    return 180.0 - (z - cz)


def dessine(s: int, i: int, x: float, y: float, sens: float, alpha: float, rot: float, ec: float, additif: bool):
    # image i de la bande s, posee sur son point d'appui (x, y)
    k = i % SN[s]
    w = SW[s]
    h = SH[s]
    n = reel(SN[s])
    p = SPX[s]
    b = SDE[s] if env else h - SDE[s]
    v0 = 1.0 if env else 0.0
    vh = -1.0 if env else 1.0
    if sens >= 0.0:
        tuile(s, x - p * ec, y - b * ec, w * ec, h * ec, reel(k) / n, v0, 1.0 / n, vh, alpha, rot, p / w, b / h, additif)
    else:
        tuile(s, x - (w - p) * ec, y - b * ec, w * ec, h * ec, reel(k + 1) / n, v0, -1.0 / n, vh, alpha, rot, 1.0 - p / w, b / h, additif)


def centre(s: int, i: int, x: float, y: float, sens: float, alpha: float, rot: float, ec: float, additif: bool):
    k = i % SN[s]
    w = SW[s] * ec
    h = SH[s] * ec
    n = reel(SN[s])
    if sens >= 0.0:
        tuile(s, x - w * 0.5, y - h * 0.5, w, h, reel(k) / n, 0.0, 1.0 / n, 1.0, alpha, rot, 0.5, 0.5, additif)
    else:
        tuile(s, x - w * 0.5, y - h * 0.5, w, h, reel(k + 1) / n, 0.0, -1.0 / n, 1.0, alpha, rot, 0.5, 0.5, additif)


def moitie(s: int, i: int, x: float, y: float, sens: float, v0: float, v1: float):
    # une partie en hauteur seulement : jambes de la course, buste du lancer
    k = i % SN[s]
    w = SW[s]
    h = SH[s]
    n = reel(SN[s])
    b = h - SDE[s]
    haut0 = SDE[s] * -1.0 + h * (1.0 - v1) if env else h * v0 - b
    va = v1 if env else v0
    vh = v0 - v1 if env else v1 - v0
    if sens >= 0.0:
        tuile(s, x - SPX[s], y + haut0, w, h * (v1 - v0), reel(k) / n, va, 1.0 / n, vh, 1.0, 0.0, 0.5, 0.5, False)
    else:
        tuile(s, x - w + SPX[s], y + haut0, w, h * (v1 - v0), reel(k + 1) / n, va, -1.0 / n, vh, 1.0, 0.0, 0.5, 0.5, False)


def plein(s: int, x: float, y: float, w: float, h: float, alpha: float):
    tuile(s, x, y, w, h, 0.0, 0.0, 1.0, 1.0, alpha, 0.0, 0.5, 0.5, False)


def dessinennemi(i: int):
    g = E_g[i]
    x = px(E_x[i])
    y = py(E_z[i])
    if x < -90.0 or x > 730.0:
        return
    alpha = 1.0
    rot = 0.0
    if E_do[i] > 0.0:
        rot = min(83.0, E_do[i] * 286.0) * (-1.0 if E_vx[i] < 0.0 else 1.0)
        alpha = clamp((1.5 - E_do[i]) * 2.0, 0.0, 1.0)
    s = GS[g]
    k = ent(E_t[i] * SIPS[s])
    if GK[g] == G_ours:
        k = ent(E_an[i] / 1.1 * reel(SN[s]))
    if GK[g] == G_voiture and E_pa[i] == 0.0:
        k = 0
    sens = 1.0 if GF[g] == 0 or E_s[i] == reel(GF[g]) else -1.0
    if GK[g] == K_haut:
        env = True
        dessine(s, k, x, y - 19.0, sens, alpha, rot, 1.0, False)
        env = False
    elif GK[g] == G_baril:
        centre(s, 0, x, y - 18.0, 1.0, alpha, E_ro[i], 1.0, False)
        if E_ec[i] > 0.0:
            centre(s, 0, x, y - 18.0, 1.0, 0.7, E_ro[i], 1.0, True)
    elif GVOLE[g] == 1:
        centre(s, k, x, y, sens, alpha, rot, 1.0, False)
        if E_ec[i] > 0.0:
            centre(s, k, x, y, sens, 0.7, rot, 1.0, True)
    else:
        dessine(s, k, x, y, sens, alpha, rot, 1.0, False)
        if E_ec[i] > 0.0:
            dessine(s, k, x, y, sens, 0.7, rot, 1.0, True)


def dessinboss():
    x = px(bx)
    y = py(bz)
    s = BOR[bg]
    k = ent(temps * 12.0)
    if be == E_ANN:
        x = x + sin(bt * 60.0) * 2.0
    if be == E_CHARGE:
        s = BOA[bg]
        k = ent(temps * 22.0)
    if be == E_FREINE:
        s = BOA[bg]
        k = 3
    if be == E_COINCE:
        s = BOA[bg]
        k = SN[s] - 1
        x = x + sin(bt * 40.0) * 1.5
    if be == E_MORD or be == E_TIR or be == E_SOUFFLE or be == E_ASPIRE or be == E_COEUR or be == E_QUEUE:
        s = BOA[bg]
        d = BOD[bg]
        q = min(0.5, bt / 1.1) if be == E_MORD else (0.5 if be == E_ASPIRE or be == E_COEUR else (bt % d) / d)
        k = min(SN[s] - 1, ent((q * 2.0 if q < 0.5 else 2.0 - q * 2.0) * reel(SN[s])))
    # le dino bascule sur ses pattes avant et reste plante
    ang = 0.0
    if bg == 0 and be == E_MORD:
        ang = -0.45 * clamp((bt - 0.1) / 0.16, 0.0, 1.0)
    if bg == 0 and be == E_COINCE:
        ang = -0.45 * clamp(bte / 0.3, 0.0, 1.0) + sin(bt * 40.0) * 0.012
    x2 = x + 60.0 * cos(ang) - 60.0
    y2 = y + 60.0 * sin(ang)
    dessine(s, k, x2, y2, bsens, clamp(3.0 - bfini, 0.0, 1.0), ang * 57.3, 1.0, False)
    if becl > 0.0:
        dessine(s, k, x2, y2, bsens, 0.45, ang * 57.3, 1.0, True)
    if bfini <= 0.0:
        for q0 in range(bfeu):
            w = temps * 1.3 + reel(q0) * 6.283 / reel(bfeu)
            centre(S_feuille, 0, x + cos(w) * 72.0, y - 96.0 + sin(w) * 62.0, 1.0, 1.0, w * 57.3, 1.0, False)
        for q0 in range(kn):
            rot = sin(Kt[q0] * 30.0) * 23.0 if Kt[q0] > 0.0 else 0.0
            tuile(S_cloche, px(Kx[q0]) - SW[S_cloche] * 0.5, py(bz + 236.0), SW[S_cloche], SH[S_cloche], 0.0, 0.0, 1.0, 1.0, 0.45 if Kr[q0] > 0.0 and Kt[q0] <= 0.0 else 1.0, rot, 0.5, 0.0, False)
            if be != E_SONNE and Kr[q0] <= 0.0 and abs(Kx[q0] - bx) < 200.0:
                tuile(S_cloche, px(Kx[q0]) - SW[S_cloche] * 0.5, py(bz + 236.0), SW[S_cloche], SH[S_cloche], 0.0, 0.0, 1.0, 1.0, 0.3 + 0.3 * sin(temps * 8.0), 0.0, 0.5, 0.0, True)
                tuile(S_t_fleche, px(Kx[q0]) - 16.0, py(bz + 192.0) + abs(sin(temps * 6.0)) * 6.0, 32.0, 32.0, 0.0, 0.0, 1.0, 1.0, 1.0, 180.0, 0.5, 0.5, False)
        fr = (bg == 0 and be == E_COINCE) or (bg == 1 and be == E_ASPIRE) or (bg == 2 and be == E_COEUR) or (bg > 2 and be == E_SONNE)
        if fr:
            dessine(s, k, x2, y2, bsens, 0.28 + 0.24 * sin(bt * 14.0), ang * 57.3, 1.0, True)
            u = x + BOTX[bg] * bsens
            plein(S_t_fleche, u - 16.0, y - BOTZ[bg] - 40.0 - abs(sin(bt * 7.0)) * 7.0, 32.0, 32.0, 1.0)
            if bg != 1 and bg != 2:
                for q0 in range(3):
                    w = bt * 5.0 + reel(q0) * 2.1
                    centre(S_etoile, ent(bt * 8.0), u + cos(w) * 30.0, y - BOTZ[bg] + 4.0 + sin(w) * 7.0, 1.0, 1.0, 0.0, 0.6, False)

def dessinjoueur():
    if jinvul > 0.0 and jdort <= 0.0 and jinvul % 0.14 > 0.08 and jchoc <= 0.0:
        return
    x = px(jx)
    y = py(jz)
    if mode == 1:
        centre(CDV[carte] if moi == 1 else CPV[carte], ent(temps * 20.0), x, y, 1.0, jalpha, jvz * -0.064, 1.0, False)
        return
    if mode == 2 and (CDV[carte] if moi == 1 else CPV[carte]) >= 0:
        dessine(CDV[carte] if moi == 1 else (CPD[carte] if duo else CPV[carte]), ent(temps * 18.0), x, y, 1.0, jalpha, -28.0 if jdort > 0.0 else (0.0 if jsol else jvz * -0.022), 1.0, False)
        return
    env = jinv
    dessinpied(x, y)
    env = False


def dessinpied(x: float, y: float):
    pers = CDUO[carte] if moi == 1 else perso
    if jdort > 0.0:
        dessine(PTOU[pers], 0, x, y, jsens, jalpha, jsens * -1.0 * min(69.0, (1.3 - jdort) * 172.0), 1.0, False)
        return
    if jchoc > 0.0:
        dessine(PTOU[pers], 0, x, y, jsens, jalpha, 0.0, 1.0, False)
        return
    ssaut = PSAU[pers]
    if mode == 2 and jsol:
        dessine(ssaut, 0, x, y + 2.0, 1.0, jalpha, 7.0, 1.0, False)
        return
    if jsol and VU_s[moi] == 0:
        VU_t[moi] = temps
    VU_s[moi] = 1 if jsol else 0
    s = PREP[pers]
    k = ent(jt * 10.0)
    if not jsol:
        s = ssaut
        k = ent(clamp((520.0 - (jvz * -1.0 if jinv else jvz)) / 1000.0, 0.0, 0.98) * reel(SN[s]))
    elif abs(jvx) > 25.0:
        s = PCOU[pers]
        k = ent(jt * 24.0)
    elif PREC[pers] >= 0 and temps >= VU_t[moi] and temps - VU_t[moi] < 0.12:
        s = PREC[pers]
        k = 0
    if jlance > 0.0 and not jsol and SN[s] > 3 and jalpha >= 1.0:
        # en l'air : jambes du saut, buste du lancer
        l = PLANC[pers]
        kl = min(SN[l] - 1, ent((1.0 - jlance / 0.26) * reel(SN[l])))
        moitie(s, k, x, y, jsens, (SH[s] - SDE[s] - 33.0) / SH[s], 1.0)
        moitie(l, kl, x, y, jsens, 0.0, (SH[l] - SDE[l] - 29.0) / SH[l])
        return
    if jlance > 0.0 and jsol:
        l = PLANC[pers]
        kl = min(SN[l] - 1, ent((1.0 - jlance / 0.26) * reel(SN[l])))
        if jalpha < 1.0 and abs(jvx) > 25.0:
            dessine(s, k, x, y, jsens, jalpha, 0.0, 1.0, False)
        elif abs(jvx) <= 25.0:
            dessine(l, kl, x, y, jsens, jalpha, 0.0, 1.0, False)
        else:
            moitie(s, k, x, y, jsens, 0.62, 1.0)
            moitie(l, kl, x, y, jsens, 0.0, 0.66)
        return
    dessine(s, k, x, y, jsens, jalpha, 0.0, 1.0, False)


def dessinfx(i: int):
    if X_t[i] < 0.0:
        return
    x = px(X_x[i])
    y = py(X_z[i])
    k = 1.0 - X_t[i] / X_d[i]
    r = X_r[i]
    if X_g[i] == 0:
        c = X_c[i]
        rect(1.0, 0.95 if c == 0 else (0.63 if c == 1 else 0.32), 0.6 if c == 0 else 0.03, 1.0, x, y, r, r)
    elif X_g[i] == 1:
        w = r * (1.6 - k * 0.6) * 2.0
        plein(S_nuee, x - w * 0.5, y - w * 0.5, w, w, k * 0.7)
    elif X_g[i] == 2:
        plein(S_zzz, x, y, r, r, k)
    else:
        plein(S_bulle, x, y, r * 2.0, r * 2.0, k)


def couche(a: int, b: int, f: float):
    # couche du decor : f = vitesse par rapport au sol ; les lointains glissent de haut en bas selon la hauteur de la camera
    y = py(haut)
    for i in range(a, b):
        t = LAY[i]
        x = reel(i - a) * 832.0 - (cx - 320.0) * f
        if t >= 0 and x < 640.0 and x > -832.0:
            if f < 1.0:
                y = (360.0 - SH[t]) * clamp((haut - 180.0 - cz) / max(1.0, haut - 360.0), 0.0, 1.0)
            plein(t, x, y, 832.0, SH[t], 1.0)


def dessinmonde():
    if CCIEL[carte] >= 0:
        d = (cx * (0.12 if CGEANT[carte] == 1 else 0.25)) % 832.0
        y = min(0.0, -120.0 + (cz - 180.0) * 0.12)
        if mode == 2:
            y = -195.0 * (CHAUT[carte] - 180.0 - cz) / (CHAUT[carte] - 360.0)
        for k in range(2):
            plein(CCIEL[carte], reel(k) * 832.0 - d, y, 832.0, 555.0, 1.0)
    if CGEANT[carte] == 1:
        w = 120.0 + (cx - 320.0) * 0.62 + sin(temps * 0.12) * 60.0
        dessine(S_tonnerre_marche, ent(temps * SIPS[S_tonnerre_marche]), 320.0 + (w - cx) * 0.55 + cx * 0.16, py(120.0) * 0.5 + 190.0, 1.0, 1.0, 0.0, 1.0, False)
        rect(0.023, 0.028, 0.14, 0.22, 0.0, 0.0, 640.0, 360.0)
    couche(CLO0[carte], CLO1[carte], 0.2)
    couche(CMO0[carte], CMO1[carte], 0.5)
    couche(CSO0[carte], CSO1[carte], 1.0)
    for o in range(COB0[carte], COB1[carte]):
        if not (duo and CDUO[carte] == 4 and OBS[o] == S_boulon_bras):
            dessine(OBS[o], ent(temps * 8.0), px(OBX[o]), py(OBZ[o]), 1.0, 1.0, 0.0, 1.0, False)
    for t in range(CTR0[carte], CTR1[carte]):
        for k in range(13):
            rect(1.0, 0.75, 0.2, 0.5, px(TRX[t] + reel(k - 6) / 6.0 * TRA[t]), py(TRZ[t] + 24.0 + reel(k - 6) / 6.0 * TRB[t]), 2.0, 2.0)
        dessine(CNACS[carte], 0, px(TRX[t] + sin(temps * 0.9 + TRP[t]) * TRA[t]), py(TRZ[t] + sin(temps * 0.9 + TRP[t]) * TRB[t]), 1.0, 1.0, 0.0, 1.0, False)
    for t in range(CTA0[carte], CTA1[carte]):
        dessine(S_tambour, 0, px(TAX[t]), py(TAZ[t]), 1.0, 1.0, 0.0, 1.0, False)
    for i in range(NP):
        if P_on[i] == 1 and abs(P_x[i] - cx) < 340.0:
            centre(S_etoile if P_g[i] == 0 else (S_coeur if P_g[i] == 1 else (S_cube if P_g[i] == 2 else S_lettre)), P_g[i] - 3 if P_g[i] >= 3 else ent(temps * 8.0) + i, px(P_x[i]), py(P_z[i] + sin(temps * 3.0 + reel(i)) * 3.0), 1.0, 1.0, 0.0, 1.0, False)
    for i in range(NE):
        if E_on[i] == 1:
            dessinennemi(i)
    if bon:
        dessinboss()
    if CCOMP[carte] == 1 and qn > 30 and not (duo and CCC[carte] == PCOU[CDUO[carte]]):
        dessine(CCC[carte] if Q_v[qi] > 40.0 else CCR[carte], ent(temps * (24.0 if Q_v[qi] > 40.0 else (0.0 if CCC[carte] == CCR[carte] else 10.0))), px(Q_x[qi] - jsens * (26.0 if abs(jvx) < 20.0 else 14.0)), py(Q_z[qi]), Q_s[qi], 1.0, 0.0, 1.0, False)
    if CPOUR[carte] >= 0:
        xp = cx - 262.0 + sin(temps * 1.7) * 22.0
        dessine(CPOUR[carte], ent(temps * 22.0), px(xp), py(sol(xp)), -1.0, 1.0, 0.0, 1.0, False)
    for k in range(CBB0[carte], CBB1[carte]):
        zb = max(sol(BAX[k]), 0.0)
        for q0 in range(14):
            uu = (reel(q0) / 14.0 + temps * 0.25 * BAS[k] + 9000.0) % 1.0
            rect(1.0, 0.8, 0.3, (0.55 + 0.45 * sin(temps * 4.0)) * sin(uu * 3.14159), px(BAX[k]) + sin(uu * 9.0 + reel(q0)) * 9.0, py(zb + uu * (plafond(BAX[k]) - zb)), 4.0, 4.0)
    if duo:
        echange()
        dessinjoueur()
        echange()
    dessinjoueur()
    if duo and jappel > 0.0:
        plein(S_t_attends, px(jx) - 60.0, py(jz + 102.0), 120.0, 16.0, 1.0)
    if duo and ojappel > 0.0:
        plein(S_t_attends, px(ojx) - 60.0, py(ojz + (68.0 if CDUO[carte] == 4 else 98.0)), 120.0, 16.0, 1.0)
    if duo and titre > 0.0:
        plein(S_t_j1, px(jx) - 20.0, py(jz + 102.0), 40.0, 16.0, 1.0)
        plein(S_t_j2, px(ojx) - 20.0, py(ojz + (68.0 if CDUO[carte] == 4 else 98.0)), 40.0, 16.0, 1.0)
    for i in range(NB):
        if B_on[i] == 1:
            g = B_g[i]
            x = px(B_x[i])
            y = py(B_z[i])
            if g == 5:
                centre(S_onde, ent(B_t[i] * 14.0), x, y, 1.0, 1.0, 0.0, 1.0, False)
            elif g == 3:
                centre(S_anneau, ent(B_t[i] * 12.0), x, y, 1.0, 1.0, 0.0, 1.0, False)
            elif g == 1:
                centre(S_note, 0, x, y, 1.0, 1.0, sin(B_t[i] * 5.0) * 17.0, 1.0, False)
            else:
                centre(B_s[i], 0, x, y, 1.0, 1.0, 0.0 if B_s[i] == S_glacon else B_t[i] * (-400.0 if B_vx[i] < 0.0 else 400.0), 1.0, False)
            if g == 2 and mode == 0:
                rect(0.0, 0.0, 0.0, 0.5, x - 12.0, py(sol(B_x[i])) - 2.0, 24.0, 3.0)
    for i in range(NT):
        if T_on[i] == 1:
            centre(S_bulle if CPV[carte] == S_grillon else S_etoile, ent(T_t[i] * 24.0), px(T_x[i]), py(T_z[i]), 1.0, 1.0, T_t[i] * 690.0, 0.8, False)
    for i in range(NX):
        if X_on[i] == 1:
            dessinfx(i)
    couche(CAV0[carte], CAV1[carte], 1.0)
    couche(CPP0[carte], CPP1[carte], 1.3)
    ambiance()


def ambiance():
    a = CAMB[carte]
    for i in range(40):
        v = A_v[i]
        x = (A_x[i] - cx * (0.6 + v * 0.6) + 66000.0) % 660.0 - 10.0
        t = temps + A_y[i]
        if a == 0:
            rect(1.0, 0.7, 0.3, 0.1 + 0.08 * sin(t), x, A_y[i] + sin(t * 0.5) * 10.0, 1.5, 1.5)
        elif a == 1:
            rect(1.0, 0.8, 0.25, (0.5 + 0.5 * sin(t * 2.2)) * 0.85, x, A_y[i] + sin(t * 0.7) * 14.0, 2.0, 2.0)
        elif a == 4:
            rect(0.8, 0.87, 0.98, 0.55, x + sin(t * 1.4) * 14.0, 380.0 - (A_y[i] + temps * 20.0 * v) % 380.0, 4.0 * v + 1.5, 2.0)
        elif a == 5:
            rect(1.0, 1.0, 1.0, 0.85, x + sin(t * 1.2) * 12.0, (A_y[i] + temps * 34.0 * v) % 380.0 - 10.0, 2.0, 2.0)
        elif a == 6:
            rect(0.6, 0.75, 0.9, 0.4, x, (A_y[i] + temps * 420.0 * v) % 400.0 - 20.0, 1.0, 13.0 * v)
        elif a == 2:
            rect(0.74, 0.83, 1.0, 0.45, x + sin(t * 1.6) * 14.0, (A_y[i] + temps * 24.0 * v) % 380.0, 3.0 * v + 1.0, 2.0)
        else:
            plein(S_bulle, x + sin(t * 2.0) * 5.0, 380.0 - (A_y[i] + temps * 26.0 * v) % 380.0, 3.0 + v * 4.0, 3.0 + v * 4.0, 0.45)


def chiffres(n: int, x: float, y: float, ec: float):
    c = n // 100
    d = (n // 10) % 10
    if c > 0:
        tuile(S_chiffres, x - 12.0 * ec, y, 12.0 * ec, 16.0 * ec, reel(c) / 10.0, 0.0, 0.1, 1.0, 1.0, 0.0, 0.5, 0.5, False)
    tuile(S_chiffres, x, y, 12.0 * ec, 16.0 * ec, reel(d) / 10.0, 0.0, 0.1, 1.0, 1.0, 0.0, 0.5, 0.5, False)
    tuile(S_chiffres, x + 12.0 * ec, y, 12.0 * ec, 16.0 * ec, reel(n % 10) / 10.0, 0.0, 0.1, 1.0, 1.0, 0.0, 0.5, 0.5, False)


def bilan():
    a = clamp(tecran / 0.35, 0.0, 1.0)
    y0 = (1.0 - a) * (1.0 - a) * -340.0
    rect(0.0, 0.0, 0.01, 0.75 * a, 0.0, 0.0, 640.0, 360.0)
    if tecran > blet() and (complet() or tecran > bgde(2)):
        for i in range(46):
            t = tecran - blet()
            y = t * (55.0 + reel(i % 5) * 16.0) - reel((i * 53) % 390)
            if y > 0.0:
                c = i % 5
                rect(1.0 if c < 2 else (0.1 if c == 2 else (0.2 if c == 3 else 0.63)), 0.1 if c == 0 else (0.63 if c < 4 else 0.25), 0.1 if c == 0 else (0.03 if c == 1 else (1.0 if c != 3 else 0.2)), 1.0, (reel((i * 97) % 640) + sin(tecran * 2.0 + reel(i)) * 14.0 + 640.0) % 640.0, y % 390.0 - 10.0, 4.0, 3.0 + 3.0 * abs(sin(tecran * 5.0 + reel(i))))
    plein(S_t_bilan, 100.0, 64.0 + y0, 440.0, 250.0, 1.0)
    dessine(S_repos, ent(tecran * SIPS[S_repos]), 56.0, 330.0 + y0, 1.0, 1.0, 0.0, 1.0, False)
    if duo:
        if CDUO[carte] == 4:
            dessine(S_boulon_marche, 0, 584.0, 330.0 + y0, -1.0, 1.0, 0.0, 1.0, False)
        else:
            dessine(S_val_repos, ent(tecran * SIPS[S_val_repos]), 584.0, 330.0 + y0, -1.0, 1.0, 0.0, 1.0, False)
    plein(CFB[carte], 0.0, 4.0 + y0, 640.0, 60.0, 1.0)
    plein(S_t_niv_0 + CNIV[carte] * 2, 195.0, 75.0 + y0, 250.0, 21.0, 1.0)
    for k in range(3):
        x = 256.0 + reel(k) * 64.0
        y = (122.0 if k == 1 else 126.0) + y0
        centre(S_gde_vide, 0, x, y, 1.0, 1.0, 0.0, 1.0, False)
        if tecran > bgde(k):
            centre(S_gde_etoile, 0, x, y, 1.0, 1.0, 0.0, pop(tecran - bgde(k)), False)
    n = ent(reel(bne()) * clamp((tecran - 0.7) / bdur(), 0.0, 1.0))
    centre(S_etoile, ent(tecran * 8.0), 138.0, 178.0 + y0, 1.0, 1.0, 0.0, 1.0, False)
    p = reel(n) / max(1.0, reel(etot))
    rect(1.0, 0.63, 0.03, 1.0, 227.0, 174.0 + y0, 184.0 * p, 8.0)
    rect(1.0, 0.89, 0.4, 1.0, 227.0, 174.0 + y0, 184.0 * p, 2.0)
    rect(0.009, 0.004, 0.013, 1.0, 319.0, 173.0 + y0, 2.0, 10.0)
    rect(0.009, 0.004, 0.013, 1.0, 374.2, 173.0 + y0, 2.0, 10.0)
    chiffres(n, 436.0, 170.0 + y0, 1.0)
    chiffres(etot, 486.0 if etot > 99 else 474.0, 170.0 + y0, 1.0)
    for k in range(6):
        x = 240.0 + reel(k) * 32.0
        t = tecran - blet() - reel(k) * 0.14
        centre(S_lettre_vide, k, x, 220.0 + y0, 1.0, 1.0, 0.0, 1.0, False)
        if L_on[k] == 1 and t > 0.0:
            centre(S_lettre, k, x, 220.0 + y0 - (abs(sin(tecran * 4.0 - reel(k) * 0.5)) * 4.0 if complet() and tecran > bvie() else 0.0), 1.0, 1.0, 0.0, pop(t), False)
    if complet() and tecran > bvie():
        centre(S_coeur, 0, 442.0, 219.0 + y0, 1.0, 1.0, 0.0, pop(tecran - bvie()), False)
        plein(S_t_vie, 450.0, 210.0 + y0, 60.0, 20.0, 1.0)
    s = ent(ttps * clamp(tecran - 0.5, 0.0, 1.0))
    chiffres(s // 60, 235.0, 255.0 + y0, 1.0)
    chiffres(s % 60, 267.0, 255.0 + y0, 1.0)
    centre(S_coeur, 0, 402.0, 263.0 + y0, 1.0, 1.0, 0.0, 1.0, False)
    chiffres(cmax, 414.0, 255.0 + y0, 1.0)
    if tecran > bfin():
        plein(S_t_suite_inv if lien == 2 else S_t_suite, 100.0, 278.0 + y0, 440.0, 18.0, 0.65 + 0.35 * sin(tecran * 5.0))


def affichage():
    pc = min(21.0, 126.0 / reel(cmax))
    for k in range(6):
        centre(S_lettre if L_on[k] == 1 else S_lettre_vide, k, 88.0 + reel(k) * 18.0, 44.0, 1.0, 1.0, 0.0, 0.6, False)
    if motT > 0.0:
        v = clamp(min(motT * 2.0, (3.0 - motT) * 4.0), 0.0, 1.0)
        for k in range(6):
            centre(S_lettre, k, 215.0 + reel(k) * 42.0, 150.0 - abs(sin(motT * 5.0 - reel(k) * 0.5)) * 12.0, 1.0, v, 0.0, 1.4, False)
        plein(S_t_mot, 160.0, 174.0, 320.0, 30.0, v)
    if duo:
        # joueur 2 a droite
        for i in range(cmax):
            centre(S_coeur, 0, 620.0 - reel(i) * pc, 20.0, 1.0, 1.0 if i < ocoeurs else 0.25, 0.0, 1.0, False)
        plein(S_t_nom_1 if CDUO[carte] == 4 else S_t_nom_0, 556.0 - reel(cmax) * pc, 12.0, 70.0, 16.0, 1.0)
        plein(S_t_nom_2, 14.0 + reel(cmax) * pc, 12.0, 70.0, 16.0, 1.0)
        if ojtriple > 0.0:
            centre(S_cube, 0, 620.0, 44.0, 1.0, 1.0, 0.0, 0.55, False)
            rect(0.09, 0.05, 0.12, 1.0, 542.0, 40.0, 64.0, 8.0)
            rect(1.0, 0.82, 0.2, 1.0, 543.0, 41.0, 62.0 * ojtriple / 12.0, 6.0)
    if jtriple > 0.0:
        centre(S_cube, 0, 20.0, 70.0, 1.0, 1.0, 0.0, 0.55, False)
        rect(0.09, 0.05, 0.12, 1.0, 34.0, 66.0, 64.0, 8.0)
        rect(1.0, 0.82, 0.2, 1.0, 35.0, 67.0, 62.0 * jtriple / 12.0, 6.0)
    for i in range(cmax):
        centre(S_coeur, 0, 20.0 + reel(i) * pc, 20.0, 1.0, 1.0 if i < coeurs else 0.25, 0.0, 1.0, False)
    centre(S_etoile, 0, 20.0, 44.0, 1.0, 1.0, 0.0, 1.0, False)
    chiffres(etoiles, 50.0 if etoiles > 99 else 38.0, 36.0, 1.0)
    if bon and bfini <= 0.0:
        rect(0.009, 0.004, 0.013, 1.0, 168.0, 336.0, 304.0, 12.0)
        rect(0.1, 0.014, 0.03, 1.0, 170.0, 338.0, 300.0, 8.0)
        rect(1.0, 0.1, 0.07, 1.0, 170.0, 338.0, 300.0 * max(0.0, bv / bvm), 8.0)
        plein(BOL[bg], 160.0, 312.0, 320.0, 24.0, 1.0)
        if bg == 4 and bv > bvm * 0.5 and titre <= 0.0:
            plein(S_t_vasy if be == E_SONNE else S_t_cloche, 120.0, 296.0, 400.0, 22.0, 1.0)
    if titre > 0.0:
        plein(CTI[carte], 0.0, 56.0, 640.0, 80.0, clamp(min(titre, (3.0 - titre) * 3.0), 0.0, 1.0))


def dessinmenu(x: float, y: float):
    for k in range(mn):
        c = M_e[k]
        t = MENU[c]
        if c == 2:
            t = S_t_niv_0 + niv * 2
        if c == 3:
            t = S_t_dif_0 + dif * 2
        if c == 4:
            t = S_t_son_0 + (2 if muet else 0)
        if c == 14:
            t = S_t_mus_0 + (22 if muet else ent(volm) * 2)
        if c == 15:
            t = S_t_eff_0 + (22 if muet else ent(volv) * 2)
        if c == 9:
            t = S_t_duo_0 + (2 if duo else 0)
        if c == 10:
            t = S_t_ligne_0 + (4 if lpair else (2 if lien == 1 or lhote else 0))
        yk = y + reel(k) * (25.0 if pause else min(23.5, 165.0 / reel(mn)))
        if k == sel:
            rect(0.009, 0.004, 0.013, 0.72, x - 150.0, yk + 1.0, 300.0, 22.0)
            centre(S_etoile, ent(tecran * 10.0), x - 136.0, yk + 12.0, 1.0, 1.0, 0.0, 0.8, False)
        plein(t + (1 if k == sel else 0), x - 150.0, yk, 300.0, 25.0, 1.0)


def dessinecran():
    rect(0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 640.0, 360.0)
    if ecran == 0:
        plein(S_fond_titre, sin(tecran * 0.13) * 8.0 - 10.0, sin(tecran * 0.17) * 3.0 - 5.0, 660.0, 371.0, 1.0)
        for i in range(24):
            rect(1.0, 0.86, 0.5, 0.35 + 0.3 * sin(tecran * 2.0 + A_y[i]), (A_x[i] + tecran * 14.0 * A_v[i]) % 660.0 - 10.0, A_y[i] + sin(tecran * 0.8 + A_x[i]) * 12.0, 2.0, 2.0)
        plein(S_logo, TLX, TLY + sin(tecran * 1.6) * 3.0, SW[S_logo], SH[S_logo], 1.0)
        dessinmenu(TMX, TMY - 3.0)
        plein(S_t_aide_0 + dif, 0.0, 324.0, 640.0, 16.0, 1.0)
        plein(S_t_touches2 if duo else S_t_touches, 0.0, 340.0, 640.0, 18.0, 1.0)
        if fondu > 0.0:
            rect(0.0, 0.0, 0.0, fondu, 0.0, 0.0, 640.0, 360.0)
        return
    if ecran == 1:
        z = 1.0 + min(tplan, 12.0) * 0.004
        img(CINE0 + plan, 320.0 - 320.0 * z, 162.0 - 180.0 * z, 640.0 * z, 360.0 * z)
        img(SOUS0 + plan, 0.0, 312.0, 640.0, 48.0)
        rect(0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 640.0, 16.0)
        if tplan < 0.3:
            rect(0.0, 0.0, 0.0, 1.0 - tplan / 0.3, 0.0, 0.0, 640.0, 360.0)
        if tenu > 0.25:
            rect(1.0, 0.63, 0.03, 1.0, 560.0, 8.0, 70.0 * min(1.0, tenu / 1.1), 4.0)
        return
    if ecran == 4:
        tf = tecran - 12.0
        plein(S_titre, 0.0, 0.0, 640.0, 360.0, 0.35 if tf < 0.0 else 0.16)
        if tf < 0.0:
            plein(S_t_fin, 0.0, 50.0, 640.0, 280.0, 1.0)
            chiffres(etoiles, 316.0, 137.0, 1.0)
        else:
            yf = min(tf * 38.0, HCRED + 190.0)
            plein(S_t_credits, 0.0, 355.0 - yf, 640.0, SH[S_t_credits], 1.0)
            if tf * 38.0 > HCRED + 190.0:
                plein(S_t_revient, 100.0, 318.0, 440.0, 18.0, 1.0)
        return
    dessinmonde()
    if ecran != 3:
        affichage()
    if fondu > 0.0:
        rect(0.0, 0.0, 0.0, fondu, 0.0, 0.0, 640.0, 360.0)
    if ecran == 3:
        bilan()
    if pause:
        rect(0.0, 0.0, 0.01, 0.6, 0.0, 0.0, 640.0, 360.0)
        plein(S_t_pause, 0.0, 64.0, 640.0, 60.0, 1.0)
        dessinmenu(320.0, 134.0)


# ---------------------------------------------------------------- jeu en ligne
def lu(k):
    return REC[rp + k]


def arrive():
    # l'ami arrive en cours de carte : il se place a cote du joueur 1
    xd = jx
    zd = jz
    sd = jsens
    vd = jinv
    echange()
    jx = xd
    jz = zd
    jsens = sd
    jinv = vd
    jvx = 0.0
    jvz = 0.0
    jsol = False
    jdort = 0.0
    jchoc = 0.0
    jlance = 0.0
    jtriple = 0.0
    jinvul = 2.0
    coeurs = cmax
    jsux = xd
    jsuz = zd
    echange()


def sortie():
    # l'invite retrouve ses propres reglages
    duo = duo0
    ppred = False
    pgen = 0
    lretard = False
    dif = 0
    relit()
    for i in range(6):
        L_on[i] = 1 if existe(i) else 0
    aumenu()


def etatlien(r: int, p: bool, s: bool):
    if s != panneau:
        panneau = s
        grand(s)
    lhote = r == 1
    if p and not lpair:
        lpair = True
        lien = r
        duo0 = duo
        lpret = -1
        lattend = 0.0
        nv = 0
        for k in range(9):
            Mt[k] = 0
            Mp[k] = 0
            Mq[k] = 0
        journal("LIGNE relie, role", reel(r), 0.0)
        if r == 1:
            if ecran > 0 and ecran < 4:
                arrive()
            duo = True
        else:
            aumenu()
    elif lpair and not p:
        lpair = False
        journal("LIGNE coupe, role", reel(lien), 0.0)
        if lien == 2:
            lien = 0
            sortie()
        else:
            lien = 0
            duo = False


def masque(m: int, q: int):
    lecho = q
    d = m
    for k in range(9):
        Mt[k] = d % 2
        if d % 2 == 1:
            Mp[k] = 1
        d = d // 2


def loin():
    # les touches de l'invite, gardees au moins un pas
    for k in range(9):
        Mt[k] = max(Mt[k], Mp[k])
    otg = Mt[0] == 1
    otd = Mt[1] == 1
    oth = Mt[2] == 1
    otb = Mt[3] == 1
    ots = Mt[4] == 1
    otx = Mt[5] == 1
    otc = Mt[8] == 1
    if Mt[6] == 1 and not lok and ecran == 1:
        vo = True
    if Mt[7] == 1 and not lpa:
        vp = True
    lok = Mt[6] == 1
    lpa = Mt[7] == 1
    if ecran == 1:
        ts = ts or ots or otx
        to = to or lok
    for k in range(9):
        Mt[k] = Mp[k] if Mt[k] == 0 else Mt[k]
        Mp[k] = 0


def lisj():
    jx = lu(0)
    jz = lu(1)
    jvx = lu(2)
    jvz = lu(3)
    jsens = 1.0 if lu(4) >= 0.0 else -1.0
    jsol = lu(5) > 0.5
    jinvul = lu(6)
    jlance = lu(7)
    jchoc = lu(8)
    jt = lu(9)
    jinv = lu(10) > 0.5
    jdort = lu(11)
    jtriple = lu(12)
    jappel = lu(14)


def recuetat():
    lretard = REC[3] > 0.5
    e = ent(REC[1])
    if e == 5:
        fondu = 1.0
        return
    if e == 0:
        if ecran != 0:
            aumenu()
        return
    c = ent(REC[2])
    if c != carte or ecran == 0:
        pose(c)
        pgen = 0
        ppred = False
        qn = 0
        bon = False
        jtab = 9999
        for i in range(NX):
            X_on[i] = 0
        journal("LIGNE carte recue", reel(c), temps)
    temps = REC[4]
    tecran = REC[5]
    pause = REC[6] > 0.5
    etoiles = ent(REC[7])
    coeurs = ent(REC[8])
    cmax = ent(REC[9])
    dif = ent(REC[10])
    m = ent(REC[11])
    for k in range(6):
        L_on[k] = m % 2
        m = m // 2
    motT = REC[12]
    np = ent(REC[13])
    if e == 1 and np >= 0:
        if ecran != 1 or np != plan:
            plan = np
            voix(plan)
    elif ecran == 1:
        tais()
    ecran = e
    tplan = REC[14]
    tenu = REC[15]
    ebase = etoiles - ent(REC[16])
    etot = ent(REC[17])
    ttps = REC[18]
    fondu = REC[19]
    titre = REC[20]
    secousse = REC[21]
    cx = REC[22]
    cz = REC[23]
    if REC[24] < 0.5:
        return
    rp = 25
    lisj()
    duo = REC[40] > 0.5
    ocoeurs = ent(REC[41])
    gn = ent(REC[42])
    if gn > 0 and gn == pgen:
        ojx = ojx + REC[43] - psx
        ojz = ojz + REC[44] - psz
        ojinvul = REC[60]
        ojlance = REC[61]
        ojtriple = REC[62]
        ojappel = REC[63]
    else:
        rp = 45
        echange()
        lisj()
        jtampon = 0.0
        jappui = 0.0
        jtenu = False
        jsux = jx
        jsuz = jz
        echange()
    pgen = gn
    ppred = gn > 0
    psx = REC[43]
    psz = REC[44]
    n = ent(REC[64])
    rp = 65
    for i in range(NE):
        E_on[i] = 1 if i < n else 0
        if i < n:
            E_g[i] = ent(lu(0))
            E_x[i] = lu(1)
            E_z[i] = lu(2)
            E_s[i] = lu(3)
            E_t[i] = lu(4)
            E_ec[i] = lu(5)
            E_do[i] = lu(6)
            E_vx[i] = lu(7)
            E_an[i] = lu(8)
            E_pa[i] = lu(9)
            E_ro[i] = lu(10)
            rp = rp + 11
    n = ent(lu(0))
    rp = rp + 1
    for i in range(NT):
        T_on[i] = 1 if i < n else 0
        if i < n:
            T_x[i] = lu(0)
            T_z[i] = lu(1)
            T_t[i] = lu(2)
            rp = rp + 3
    n = ent(lu(0))
    rp = rp + 1
    for i in range(NB):
        B_on[i] = 1 if i < n else 0
        if i < n:
            B_g[i] = ent(lu(0))
            B_s[i] = ent(lu(1))
            B_x[i] = lu(2)
            B_z[i] = lu(3)
            B_vx[i] = lu(4)
            B_t[i] = lu(5)
            rp = rp + 6
    n = ent(lu(0))
    rp = rp + 1
    for i in range(NP):
        P_on[i] = 0
    for k in range(n):
        q = ent(lu(0))
        P_on[q] = 1
        P_g[q] = ent(lu(1))
        P_x[q] = lu(2)
        P_z[q] = lu(3)
        rp = rp + 4
    bon = lu(0) > 0.5
    if bon:
        bg = ent(lu(1))
        bx = lu(2)
        bz = lu(3)
        bsens = lu(4)
        be = ent(lu(5))
        bt = lu(6)
        bte = lu(7)
        bfini = lu(8)
        becl = lu(9)
        bfeu = ent(lu(10))
        bv = lu(11)
        bvm = lu(12)
        kn = ent(lu(13))
        rp = rp + 14
        for k in range(kn):
            Kx[k] = lu(0)
            Kt[k] = lu(1)
            Kr[k] = lu(2)
            rp = rp + 3


def recoit():
    # une ligne de nombres de la page de liaison ; le premier dit sa nature
    g = ent(REC[0])
    if g == 1:
        etatlien(ent(REC[1]), REC[2] > 0.5, REC[3] > 0.5)
    if g == 2 and lien == 2:
        recuetat()
    if g == 3 and lien == 1:
        masque(ent(REC[1]), ent(REC[2]))
    if g == 4:
        lpret = ent(REC[1])
    if g == 5:
        t = ent(REC[1])
        if lien == 2 and ecran == 2:
            if t == 1:
                eclat(REC[2], REC[3], ent(REC[4]))
            if t == 2:
                poussiere(REC[2], REC[3], ent(REC[4]))
            if t == 3:
                dodo(REC[2], REC[3])
        if t == 4:
            joue(ent(REC[2]), REC[3])
        if t == 5 and lien == 2:
            lamusique(ent(REC[2]))
    if g == 6:
        linfo = ent(REC[1])
        tinfo = 4.0


def pasinvite(dt: float):
    if ecran == 0:
        tecran = tecran + dt
        fondu = max(0.0, fondu - dt * 2.4)
    if (ecran == 0 or pause) and not robot:
        pasmenu()
    if ecran == 2 and not pause:
        if ppred:
            predit = True
            echange()
            pasjoueur(dt)
            echange()
            predit = False
        pasparts(dt)
        traine()
    if ecran == 3:
        bilansons()
    if otg:
        Mq[0] = 1
    if otd:
        Mq[1] = 1
    if oth:
        Mq[2] = 1
    if otb:
        Mq[3] = 1
    if ots:
        Mq[4] = 1
    if otx:
        Mq[5] = 1
    if to:
        Mq[6] = 1
    if vp:
        Mq[7] = 1
    if otc:
        Mq[8] = 1
    ltic = 1 - ltic
    if ltic == 0 and lien == 2:
        m = 0
        for k in range(9):
            m = m * 2 + Mq[8 - k]
            Mq[8 - k] = 0
        pousse(reel(m))
        pousse(reel(pgen))
        pousse(ojx)
        pousse(ojz)
        pousse(1.0 if ojsol else 0.0)
        pousse(psx)
        pousse(psz)
        emet(1)


def vu(x, z):
    return abs(x - cx) < 460.0 and abs(z - cz) < 320.0


def ditj():
    pousse(jx)
    pousse(jz)
    pousse(jvx)
    pousse(jvz)
    pousse(jsens)
    pousse(1.0 if jsol else 0.0)
    pousse(jinvul)
    pousse(jlance)
    pousse(jchoc)
    pousse(jt)
    pousse(1.0 if jinv else 0.0)
    pousse(jdort)
    pousse(jtriple)
    pousse(jvise)
    pousse(jappel)


def envoi():
    # l'hote : l'etat de la partie, 30 fois par seconde
    if secondes() - lder < 0.03:
        return
    lder = secondes()
    pousse(reel(ecran))
    pousse(reel(carte))
    pousse(temps)
    pousse(tecran)
    pousse(1.0 if pause else 0.0)
    pousse(reel(etoiles))
    pousse(reel(coeurs))
    pousse(reel(cmax))
    pousse(reel(dif))
    pousse(reel(L_on[0] + L_on[1] * 2 + L_on[2] * 4 + L_on[3] * 8 + L_on[4] * 16 + L_on[5] * 32))
    pousse(motT)
    pousse(reel(plan))
    pousse(tplan)
    pousse(tenu)
    pousse(reel(etoiles - ebase))
    pousse(reel(etot))
    pousse(ttps)
    pousse(fondu)
    pousse(titre)
    pousse(secousse)
    pousse(gel)
    pousse(cx)
    pousse(cz)
    pousse(reel(lecho))
    ditj()
    pousse(1.0 if duo else 0.0)
    pousse(reel(ocoeurs))
    echange()
    ditj()
    echange()
    n = 0
    for i in range(NE):
        if E_on[i] == 1 and vu(E_x[i], E_z[i]):
            n = n + 1
    pousse(reel(n))
    for i in range(NE):
        if E_on[i] == 1 and vu(E_x[i], E_z[i]):
            pousse(reel(i))
            pousse(reel(E_g[i]))
            pousse(E_x[i])
            pousse(E_z[i])
            pousse(E_s[i])
            pousse(E_t[i])
            pousse(E_ec[i])
            pousse(E_do[i])
            pousse(E_vx[i])
            pousse(E_an[i])
            pousse(E_pa[i])
            pousse(E_ro[i])
    n = 0
    for i in range(NT):
        n = n + T_on[i]
    pousse(reel(n))
    for i in range(NT):
        if T_on[i] == 1:
            pousse(reel(i))
            pousse(T_x[i])
            pousse(T_z[i])
            pousse(T_t[i])
    n = 0
    for i in range(NB):
        n = n + B_on[i]
    pousse(reel(n))
    for i in range(NB):
        if B_on[i] == 1:
            pousse(reel(i))
            pousse(reel(B_g[i]))
            pousse(reel(B_s[i]))
            pousse(B_x[i])
            pousse(B_z[i])
            pousse(B_vx[i])
            pousse(B_t[i])
    n = 0
    for i in range(NP):
        if P_on[i] == 1 and vu(P_x[i], P_z[i]):
            n = n + 1
    pousse(reel(n))
    for i in range(NP):
        if P_on[i] == 1 and vu(P_x[i], P_z[i]):
            pousse(reel(i))
            pousse(reel(P_g[i]))
            pousse(P_x[i])
            pousse(P_z[i])
    pousse(1.0 if bon else 0.0)
    if bon:
        pousse(reel(bg))
        pousse(bx)
        pousse(bz)
        pousse(bsens)
        pousse(reel(be))
        pousse(bt)
        pousse(bte)
        pousse(bfini)
        pousse(becl)
        pousse(reel(bfeu))
        pousse(bv)
        pousse(bvm)
        pousse(reel(kn))
        for k in range(kn):
            pousse(Kx[k])
            pousse(Kt[k])
            pousse(Kr[k])
    pousse(reel(nv))
    for i in range(nv):
        pousse(reel(V_t[i]))
        pousse(V_a[i])
        pousse(V_b[i])
        pousse(V_c[i])
        pousse(reel(V_m[i]))
    nv = 0
    emet(0)


def avis():
    # petits messages par-dessus le jeu
    if tinfo > 0.0:
        plein(S_t_l_info_0 + linfo, 120.0, 60.0, 400.0, 22.0, min(1.0, tinfo * 2.0))
    if lien == 2 and lretard:
        plein(S_t_l_hote, 120.0, 164.0, 400.0, 22.0, 1.0)
    if lien == 1 and lattend > 0.4 and lpret != carte:
        plein(S_t_l_charge, 120.0, 164.0, 400.0, 22.0, 1.0)


# ---------------------------------------------------------------- evenements du moteur
def debut():
    prepare()
    if second:
        return
    relit()
    for i in range(6):
        L_on[i] = 1 if existe(i) else 0
    for i in range(5):
        N_fin[i] = 1 if existe(10 + i) else 0
    for i in range(11):
        if existe(20 + i):
            volm = reel(i)
        if existe(40 + i):
            volv = reel(i)
    for i in range(40):
        A_x[i] = alea(0.0, 660.0)
        A_y[i] = alea(0.0, 360.0)
        A_v[i] = alea(0.4, 1.0)
    musique(MUS_boutique)
    if lessai:
        pont()


def fvisite(dt: float):
    # accueil, deux joueurs, partie, pause, retour au menu : une photo a chaque fois
    tvis = tvis + dt
    if tvis < 1.6:
        return
    tvis = 0.0
    nvis = nvis + 1
    if nvis == 2 or nvis == 4 or nvis == 6 or nvis == 8 or nvis == 10:
        capture()
    if nvis == 3:
        duo = True
        dif = 1
        sel = 2
    if nvis == 5:
        ouvre(19)
    if nvis == 7:
        pause = True
        sel = 0
        faitmenu()
    if nvis == 9:
        choisit(8, 0.0)
    if nvis == 11:
        quitte()


def tick():
    if second:
        return
    if visite:
        fvisite(DeltaSeconds)
    if robot:
        photo = photo + DeltaSeconds
        if photo > INTERVALLE and ecran != 0:
            photo = 0.0
            capture()
        if (ecran == 4 and tecran > 34.0) or secondes() > DUREE:
            quitte()
    separe = duo and ecran == 2 and not pause and lien == 0
    lit()
    tinfo = max(0.0, tinfo - DeltaSeconds)
    if panneau:
        litpanneau()
        tg = False
        td = False
        th = False
        tb = False
        ts = False
        tx = False
        tc = False
        to = False
        vo = False
        vp = False
    reste = min(0.09, reste + DeltaSeconds)
    # pas fixes de 1/60 s : la partie va a la meme vitesse sur tous les ecrans
    for n in range(5):
        if reste >= 0.016666:
            reste = reste - 0.016666
            if robot:
                if lien != 2:
                    pilote()
                if duo and lien != 1:
                    echange()
                    pilote()
                    echange()
            if lien == 1:
                loin()
            if lien == 2 and not robot:
                otg = tg
                otd = td
                oth = th
                otb = tb
                ots = ts
                otx = tx
                otc = tc
            vs = ts and not as_
            vx_ = tx and not ax_
            as_ = ts
            ax_ = tx
            ovs = ots and not oas_
            ovx_ = otx and not oax_
            oas_ = ots
            oax_ = otx
            if lien == 2:
                pasinvite(0.0166667)
            elif lien == 1 and lpret != carte and ecran > 0 and ecran < 4 and lattend < 25.0:
                # les deux joueurs commencent la carte ensemble
                lattend = lattend + 0.0166667
            else:
                pas(0.0166667)
            vo = False
            vp = False
    if lien == 1:
        envoi()


def dessin():
    if second:
        return
    ech = min(reel(SizeX) / 640.0, reel(SizeY) / 360.0)
    ox = (reel(SizeX) - ech * 640.0) * 0.5
    oy = (reel(SizeY) - ech * 360.0) * 0.5
    bx1 = ox
    by1 = oy
    if secousse > 0.0:
        ox = ox + alea(-15.0, 15.0) * secousse * ech
        oy = oy + alea(-15.0, 15.0) * secousse * ech
    dessinecran()
    avis()
    ox = bx1
    oy = by1
    # bandes noires autour de l'image 16/9
    rect(0.0, 0.0, 0.0, 1.0, -1000.0, -500.0, 1000.0, 1400.0)
    rect(0.0, 0.0, 0.0, 1.0, 640.0, -500.0, 1000.0, 1400.0)
    rect(0.0, 0.0, 0.0, 1.0, -1000.0, -500.0, 2700.0, 500.0)
    rect(0.0, 0.0, 0.0, 1.0, -1000.0, 360.0, 2700.0, 500.0)
