# Assignment 3 - Computer Vision
# Name: Fernanda Coutinho Correa Calazans
# Name: Augusto Lopes Zanotelli


from __future__ import annotations
import argparse, json, sys, colorsys
from typing import Dict, List, Optional, Tuple
import cv2
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import numpy as np
import matplotlib
matplotlib.use("TkAgg")





# ── Skeleton metadata ────────────────────────────────────────
HKP_NAMES = {
    "NOSE": 0, "LEFT_EYE": 1, "RIGHT_EYE": 2, "LEFT_EAR": 3, "RIGHT_EAR": 4,
    "LEFT_SHOULDER": 5, "RIGHT_SHOULDER": 6, "LEFT_ELBOW": 7, "RIGHT_ELBOW": 8,
    "LEFT_WRIST": 9, "RIGHT_WRIST": 10, "LEFT_HIP": 11, "RIGHT_HIP": 12,
    "LEFT_KNEE": 13, "RIGHT_KNEE": 14, "LEFT_ANKLE": 15, "RIGHT_ANKLE": 16,
}
SHORT = {
    0:"NOS",1:"LEy",2:"REy",3:"LEa",4:"REa",5:"LSh",6:"RSh",7:"LEl",
    8:"REl",9:"LWr",10:"RWr",11:"LHi",12:"RHi",13:"LKn",14:"RKn",
    15:"LAn",16:"RAn",
}
LINKS = [
    (5,6),(5,11),(6,12),(11,12),(5,3),(6,4),(5,7),(7,9),(6,8),(8,10),
    (11,13),(13,15),(12,14),(14,16),(0,1),(1,3),(0,2),(2,4),
]

# ── Load calibration ────────────────────────────────────────
def load_calibration(json_path) -> dict:
    
    data = json.load(open(json_path))
    K = np.array(data["intrinsic"]["doubles"], dtype=np.float64).reshape(3,3)
    E = np.array(data["extrinsic"][0]["tf"]["doubles"], dtype=np.float64).reshape(4,4)
    w, h = int(data["resolution"]["width"]), int(data["resolution"]["height"])
    return {"K": K, "E": E, "w": w, "h": h}

# ── Load 2D skeleton points ─────────────────────────────────
    
def load_2d_points(json_path, cam_id: int) -> np.ndarray:
    """
    Return an array containing:

        (n_skeletons, n_keypoints, 2)
    """

    data = json.load(open(json_path))
    cam_key = f"camera_{cam_id}"

    if cam_key not in data:
        return np.empty((0, len(HKP_NAMES), 2), dtype=np.float64)

    skeletons = []

    # Sort skeleton_0, skeleton_1, ...
    for skel_name in sorted(
        data[cam_key].keys(),
        key=lambda s: int(s.split("_")[1])
    ):
        skel_data = data[cam_key][skel_name]
        pts = np.full((len(HKP_NAMES), 2),
                      np.nan,
                      dtype=np.float64)
        for kp_name, uv in skel_data.items():
            if kp_name in HKP_NAMES:
                kp_idx = HKP_NAMES[kp_name]
                pts[kp_idx] = uv                
        skeletons.append(pts)

    return np.stack(skeletons, axis=0)  


# ── Epipolar line helpers ────────────────────────────────────
def epipolar_line(F, pt):
    return F @ np.array([pt[0], pt[1], 1.0])






# ── Matriz antissimétrica (do exercício sparse_reconstruction) ──
# Retorna a matriz antissimetrica (feito em sala)
# matriz antissimétrica de t  ([t]x) -> 
    '''
    |  0   -tz   ty |
t = |  tz   0   -tx |
    | -ty   tx   0  |
    '''
def skew(vector):
  return np.array([[0, -vector[2], vector[1]], [vector[2], 0, -vector[0]], [-vector[1], vector[0], 0]])


# ── Matriz fundamental a partir da calibração ────────────────
def fundamental_matrix(cal1, cal2):

    # A matriz de calibração 'cal<n>' tem valores diferentes dependendo do que voce colocar primeiro. Como queremos a parte dos parametros extrinsicos, olhamos pro dicionario na chave "E" 
    R1, t1 = cal1["E"][:3, :3], cal1["E"][:3, 3]
    R2, t2 = cal2["E"][:3, :3], cal2["E"][:3, 3]

    # Posição relativa da câmera 1 para a câmera 2
    R = R2 @ R1.T
    t = t2 - R @ t1

    # Pega a matriz antissimétrica 
    T_hat = skew(t)

    # matriz essencial
    E = T_hat @ R
    
    # Retorna a matriz fundamental
    F = np.linalg.inv(cal2["K"]).T @ E @ np.linalg.inv(cal1["K"])
    return F


# ── Distância de um ponto a uma reta epipolar ────────────────
def dist_point_line(line, pt):
    a, b, c = line
    return abs(a*pt[0] + b*pt[1] + c) / np.sqrt(a**2 + b**2)


# ── Custo entre dois esqueletos ──────────────────────────────
def skeleton_distance(F, skel1, skel2):

    # Média sobre todas as juntas da distância da junta do esqueleto 2 ate a reta epipolar gerada pela mesma junta do esqueleto 1
    d = []
    for j in range(skel1.shape[0]):
        if np.isnan(skel1[j]).any() or np.isnan(skel2[j]).any():
            continue
        line = epipolar_line(F, skel1[j])
        d.append(dist_point_line(line, skel2[j]))
    return np.mean(d)


# ── Correspondência entre esqueletos ─────────────────────────
def match_skeletons(F, skels_src, skels_dst):
    # Para cada esqueleto da câmera de referência, escolhe o esqueleto da outra câmera com menor distância epipolar média.
    match = []
    for i in range(skels_src.shape[0]):
        custos = [skeleton_distance(F, skels_src[i], skels_dst[k])
                  for k in range(skels_dst.shape[0])]
        print(f"   skel {i} (ref): distâncias = {np.round(custos, 2)}")
        match.append(int(np.argmin(custos)))
    return match


# ── Triangulação (do exercício calibrated_triangulation) ─────
# Versão estendida da minha triangulate_point: em vez de 2 câmeras (ptsl, ptsr, Pl, Pr), recebe uma lista com N pontos e N matrizes P.
# Cada câmera i adiciona 3 linhas  [ P_i | 0 ... -x_i ... 0 ]  ao sistema e as incógnitas são [X, Y, Z, W, lambda_1, ..., lambda_N].

# Function to triangulate one set of corresponding image points
# to find the 3D point
def triangulate_point(pts, P):
  # Point triangulation from least squares solution.

  n_cams = len(P)

  # Prepare Matrix M - system of equations
  linhas = []
  for i in range(n_cams):
    x = pts[i].reshape(3, 1)
    L = np.zeros((3, 4 + n_cams))
    L[:, :4] = P[i]
    L[:, 4 + i] = -x[:, 0]
    linhas.append(L)

  matriz = np.vstack(linhas)

  # Perform SVD to find the 3D coordinate
  _, _, Vt = np.linalg.svd(matriz)

  # Recover the 3D point
  X = Vt[-1,:]

  return X / X[3]

# Function to triangulate all sets of corresponding image points
# calling the previous fucntion
def triangulate(skels, P):
  # N-view triangulation of the joints of one skeleton.
  # skels: lista com o mesmo esqueleto (n_joints, 2) em cada câmera
  # P    : lista com a matriz de projeção de cada câmera

  # Call the triangulate function to each joint

  n_pts = skels[0].shape[0]
  pts3D = []

  for n in range(n_pts):

    # Usa só as cameras que detectaram a junta (todas as detecções disponíveis)
    pts_n, P_n = [], []
    for c in range(len(skels)):
      if not np.isnan(skels[c][n]).any():
        pts_n.append(np.append(skels[c][n], 1))   # Usa o 1 no final para coordenada homogênea
        P_n.append(P[c])

    X = triangulate_point(pts_n, P_n)

    pts3D.append(X[:3])

  # Obtem e retorna os pontos 3D
  Pts_final_3D = np.array(pts3D).T

  return Pts_final_3D

# ── Colors ───────────────────────────────────────────────────
def make_colors(n):
    return [colorsys.hsv_to_rgb((i*0.618)%1, 0.85, 0.95) for i in range(n)]

# ── Drawing ──────────────────────────────────────────────────

def draw_skeleton(ax, pts, colors):
    
    for (i,j) in LINKS:
        ax.plot([pts[i,0],pts[j,0]], [pts[i,1],pts[j,1]],
                    color=(0.9,0.9,0.9), lw=1.5, alpha=0.5, zorder=1)


        if i in pts and j in pts:
            ax.plot([pts[i][0],pts[j][0]], [pts[i][1],pts[j][1]],
                    color=(0.9,0.9,0.9), lw=1.5, alpha=0.5, zorder=1)
    for i in range(pts.shape[0]):
        c = colors[i % len(colors)]
        ax.scatter(pts[i,0], pts[i,1], c=[c], s=60, edgecolors="white", lw=1, zorder=3)
        ax.annotate(SHORT.get(i,str(i)), (pts[i,0], pts[i,1]),
                    textcoords="offset points", xytext=(6,6), fontsize=6,
                    fontweight="bold", color=c,
                    bbox=dict(boxstyle="round,pad=0.15", fc="black", alpha=0.6, ec="none"),
                    zorder=4)
    
def draw_epilines(ax,F, pts_src, w, h, colors):

  for i in range(pts_src.shape[0]):
    c = colors[i % len(colors)]
    line = epipolar_line(F, pts_src[i])

    # calculating points on the epipolar line 
    t = np.linspace(0,w,100)
    lt = np.array([(line[2]+line[0]*tt)/(-line[1]) for tt in t])
    
    # take only line points inside the image 
    ndx = (lt>=0) & (lt<h)
    ax.plot(t[ndx],lt[ndx],color=c, lw=1.5, alpha=0.8, ls="--", zorder=2)

def draw_skeleton3D(ax, pts, color="blue"):
    for (i,j) in LINKS:
        ax.plot([pts[0,i],pts[0,j]], [pts[1,i],pts[1,j]], [pts[2,i],pts[2,j]], color)
        ax.plot([pts[0,i],pts[0,j]], [pts[1,i],pts[1,j]], [pts[2,i],pts[2,j]], "*r")
    return
    

# ── Example of using the functions ─────────

cam_ref = 2

cam_other = [0,1,3]

# Load skeletons of the reference camera 
skel_2d_path = "./captures/skeletons_2d.json"
    
skel_src = load_2d_points(skel_2d_path, cam_ref)

nskeletons = skel_src.shape[0]
njoints = skel_src.shape[1]

skel_dst = []
# Load skeletons of the other cameras
skel_dst.append(load_2d_points(skel_2d_path, cam_other[0]))
skel_dst.append(load_2d_points(skel_2d_path, cam_other[1]))
skel_dst.append(load_2d_points(skel_2d_path, cam_other[2]))


# ── ADICIONADO: calibração, matriz fundamental e correspondência ──
cal = {}
for c in [cam_ref] + cam_other:
    cal[c] = load_calibration(f"./calibrations/{c}.json")

F = []
for k in range(len(cam_other)):
    F.append(fundamental_matrix(cal[cam_ref], cal[cam_other[k]]))

    print(f"Câmera {cam_ref} -> câmera {cam_other[k]}")
    match = match_skeletons(F[k], skel_src, skel_dst[k])
    for i in range(nskeletons):
        print(f"   skel {i} da câmera {cam_ref} <-> skel {match[i]} da câmera {cam_other[k]}")

    # reordena os esqueletos da outra câmera para ficarem na mesma ordem da referência
    skel_dst[k] = skel_dst[k][match]


colors = make_colors(njoints)

    

# Load images
img1 = cv2.cvtColor(cv2.imread("./captures/" + str(f"camera_{cam_ref}_clean.jpg")), cv2.COLOR_BGR2RGB)
img2 = cv2.cvtColor(cv2.imread("./captures/" + str(f"camera_{cam_other[0]}_clean.jpg")), cv2.COLOR_BGR2RGB)
img3 = cv2.cvtColor(cv2.imread("./captures/" + str(f"camera_{cam_other[1]}_clean.jpg")), cv2.COLOR_BGR2RGB)
img4 = cv2.cvtColor(cv2.imread("./captures/" + str(f"camera_{cam_other[2]}_clean.jpg")), cv2.COLOR_BGR2RGB)

# Create figure with images of the cameras
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
fig.patch.set_facecolor("#1a1a2e")
fig.suptitle(f"Epipolar Geometry and Skeletons",
            fontsize=16, fontweight="bold", color="white", y=0.98)

ax1.imshow(img1); 
ax1.set_title(f"Camera {cam_ref} — 2D Skeletons", fontsize=13, fontweight="bold", color="white", pad=10)
ax2.imshow(img2); 
ax2.set_title(f"Camera {cam_other[0]} — 2D Skeletons", fontsize=13, fontweight="bold", color="white", pad=10)
ax3.imshow(img3); 
ax3.set_title(f"Camera {cam_other[1]} — 2D Skeletons", fontsize=13, fontweight="bold", color="white", pad=10)
ax4.imshow(img4); 
ax4.set_title(f"Camera {cam_other[2]} — 2D Skeletons", fontsize=13, fontweight="bold", color="white", pad=10)

for skel_id in range(nskeletons):

    draw_skeleton(ax1, skel_src[skel_id], colors)
    ax1.text(skel_src[skel_id,0,0],skel_src[skel_id,0,1]-40,f"Skel {skel_id}",
            color="#00FF00",fontweight="bold")
    draw_skeleton(ax2, skel_dst[0][skel_id], colors)
    ax2.text(skel_dst[0][skel_id,0,0],skel_dst[0][skel_id,0,1]-40, f"Skel {skel_id}",
            color="#00FF00",fontweight="bold")
    draw_skeleton(ax3, skel_dst[1][skel_id], colors)
    ax3.text(skel_dst[1][skel_id,0,0],skel_dst[1][skel_id,0,1]-40, f"Skel {skel_id}",
            color="#00FF00",fontweight="bold")
    draw_skeleton(ax4, skel_dst[2][skel_id], colors)
    ax4.text(skel_dst[2][skel_id,0,0],skel_dst[2][skel_id,0,1]-40, f"Skel {skel_id}",
            color="#00FF00",fontweight="bold")

    # ADICIONADO: retas epipolares das juntas da referência nas outras câmeras
    draw_epilines(ax2, F[0], skel_src[skel_id], img2.shape[1], img2.shape[0], colors)
    draw_epilines(ax3, F[1], skel_src[skel_id], img3.shape[1], img3.shape[0], colors)
    draw_epilines(ax4, F[2], skel_src[skel_id], img4.shape[1], img4.shape[0], colors)


ax1.set_xlim(0, img1.shape[1]); ax1.set_ylim(img1.shape[0], 0)
ax2.set_xlim(0, img2.shape[1]); ax2.set_ylim(img2.shape[0], 0)
ax3.set_xlim(0, img3.shape[1]); ax3.set_ylim(img3.shape[0], 0)
ax4.set_xlim(0, img4.shape[1]); ax4.set_ylim(img4.shape[0], 0)

plt.show()


# ── ADICIONADO: triangulação usando todas as câmeras ─────────
cams = [cam_ref] + cam_other
skels_all = [skel_src] + skel_dst          # mesma ordem de esqueletos em todas

# matrizes de projeção P = K [R | t]
P = []
for c in cams:
    P.append(cal[c]["K"] @ cal[c]["E"][:3, :])

skel_3d = []
for skel_id in range(nskeletons):
    # mesmo esqueleto visto por todas as câmeras
    skels = [skels_all[n][skel_id] for n in range(len(cams))]

    # Triangulate the points to obtain 3D coordinates
    X = triangulate(skels, P)              # (3, 17) - formato do draw_skeleton3D
    skel_3d.append(X)

    # erro de reprojeção (verificação)
    erros = []
    for n in range(len(cams)):
        for j in range(njoints):
            x = P[n] @ np.append(X[:, j], 1)
            erros.append(np.linalg.norm(x[:2]/x[2] - skels[n][j]))
    print(f"Esqueleto {skel_id}: erro médio de reprojeção = {np.mean(erros):.4f} px")


# ── ADICIONADO: plot dos esqueletos 3D ───────────────────────
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection="3d")
draw_skeleton3D(ax, skel_3d[0], "blue")
draw_skeleton3D(ax, skel_3d[1], "green")
ax.set_xlabel("X (m)"); ax.set_ylabel("Y (m)"); ax.set_zlabel("Z (m)")
ax.set_title("Esqueletos 3D reconstruídos por triangulação")
ax.set_aspect("equal")
plt.show()


        

        

