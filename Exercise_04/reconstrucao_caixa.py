# Assignment 4 - Computer Vision
# Name: Augusto Lopes Zanotelli

import cv2 # OpenCV: leitura das imagens e seleção de ROI
import numpy as np # operações com arrays
from matplotlib import pyplot as plt # gráficos
from mpl_toolkits.mplot3d import Axes3D # gráficos 3D
from scipy import ndimage # filtros usados nas rotinas de disparidade


# Rotinas de disparidade
# Já existia
def plane_sweep_ncc(im_l,im_r,start,steps,wid):
    """ Find disparity image using normalized cross-correlation. """
    m,n = im_l.shape

    # arrays to hold the different sums
    mean_l = np.zeros((m,n))
    mean_r = np.zeros((m,n))
    s = np.zeros((m,n))
    s_l = np.zeros((m,n))
    s_r = np.zeros((m,n))
    # array to hold depth planes
    dmaps = np.zeros((m,n,steps))

    # compute mean of patch
    ndimage.uniform_filter(im_l,wid,mean_l)
    ndimage.uniform_filter(im_r,wid,mean_r)

    # normalized images
    norm_l = im_l - mean_l
    norm_r = im_r - mean_r

    # try different disparities
    for displ in range(steps):
      # move left image to the right, compute sums

      ndimage.uniform_filter(norm_l*np.roll(norm_r,displ+start),wid,s) # sum nominator
      ndimage.uniform_filter(norm_l*norm_l,wid,s_l)
      ndimage.uniform_filter(np.roll(norm_r,displ+start)*np.roll(norm_r,displ+start),wid,s_r) # sum denominator
      # store ncc scores
      dmaps[:,:,displ] = s/np.sqrt(np.absolute(s_l*s_r))


    # pick best depth for each pixel
    best_map = np.argmax(dmaps,axis=2) + start

    return best_map

# Também ja existia
def plane_sweep_gauss(im_l,im_r,start,steps,wid):
    """ Find disparity image using normalized cross-correlation
    with Gaussian weighted neigborhoods. """
    m,n = im_l.shape

    # arrays to hold the different sums
    mean_l = np.zeros((m,n))
    mean_r = np.zeros((m,n))
    s = np.zeros((m,n))
    s_l = np.zeros((m,n))
    s_r = np.zeros((m,n))

    # array to hold depth planes
    dmaps = np.zeros((m,n,steps))

    # compute mean
    ndimage.gaussian_filter(im_l,wid,0,mean_l)
    ndimage.gaussian_filter(im_r,wid,0,mean_r)

    # normalized images
    norm_l = im_l - mean_l
    norm_r = im_r - mean_r

    # try different disparities
    for displ in range(steps):
      # move left image to the right, compute sums
      ndimage.gaussian_filter(norm_l*np.roll(norm_r,displ+start),wid,0,s)  # sum nominator
      ndimage.gaussian_filter(norm_l*norm_l,wid,0,s_l)
      ndimage.gaussian_filter(np.roll(norm_r,displ+start)*np.roll(norm_r,displ+start),wid,0,s_r) # sum denominator

      # store ncc scores
      dmaps[:,:,displ] = s/np.sqrt(s_l*s_r)

      # pick best depth for each pixel
      best_map = np.argmax(dmaps,axis=2)+ start


    return best_map

# Leitura das imagens e parâmetros de calibração (box_data.py)

# Read images
IL = cv2.imread('left.ppm') # left image
IR = cv2.imread('right.ppm')  # right image
gray1 = cv2.cvtColor(IL, cv2.COLOR_BGR2GRAY)
gray2 = cv2.cvtColor(IR, cv2.COLOR_BGR2GRAY)

print(IL.shape)


# intrinsic parameter matrix
fm = 403.657593 # Focal distantce in pixels
cx = 161.644318 # Principal point - x-coordinate (pixels) 
cy = 124.202080 # Principal point - y-coordinate (pixels) 
bl = 119.929 # baseline (mm)
# for the right camera    
right_k = np.array([[ fm, 0, cx],[0, fm, cy],[0, 0, 1.0000]])

# for the left camera
left_k = np.array([[fm, 0, cx],[0, fm, cy],[0, 0, 1.0000]])

# Extrinsic parameters
# Translation between cameras
T = np.array([-bl, 0, 0]) 
# Rotation
R = np.array([[ 1,0,0],[ 0,1,0],[0,0,1]])

print('Intrinsic Paramenters')
print('Left_K:\n', left_k)
print('Right_K:\n', right_k)

print('Extrinsic Paramenters')
print('R:\n', R)
print('T:\n', T)


# Show images 
fig, ax = plt.subplots(nrows=1, ncols=2)
plt.subplot(1, 2, 1)
plt.imshow(IL,cmap='gray')
plt.subplot(1, 2, 2)
plt.imshow(IR,cmap='gray')
plt.show(block=False)


# Preparação das imagens para o cálculo da disparidade
IL_rgb = cv2.cvtColor(IL, cv2.COLOR_BGR2RGB)    # Imagem esquerda em RGB, usada para colorir os pontos 3D
im_l = np.array(gray1, 'f')                     # Converte para float, como no notebook de mapas de profundidade
im_r = np.array(gray2, 'f')                     # Mesma coisa
m, n = im_l.shape                               # m -> linhas, n -> colunas

# Faixa de busca da disparidade
# Pela Aula 10: Z = b*f*sx / d  ->  d = b*f*sx / Z
Z_min = 1000                                    # Menor profundidade esperada da cena (mm)
Z_max = 2000                                    # Maior profundidade esperada da cena (mm)
d_max = int(bl * fm / Z_min) + 1                # Maior disparidade (ponto mais próximo)
d_min = int(bl * fm / Z_max)                    # Menor disparidade (ponto mais distante)

# starting displacement and steps
start = d_min                                   # Disparidade inicial testada
steps = d_max - d_min + 1                       # Quantidade de disparidades testadas
print('Disparidades testadas: de', start, 'até', start + steps - 1)     # Mostra a faixa de busca

# Mapa de disparidade com os dois métodos
# width for ncc
wid1 = 9
wid2 = 3
res1 = plane_sweep_ncc(im_l,im_r,start,steps,wid1)
res2 = plane_sweep_gauss(im_l,im_r,start,steps,wid2)

plt.figure()
plt.imshow(res1,'gray')
plt.title('Disparidade - NCC') # título
plt.colorbar() # barra com os valores de disparidade
plt.figure()
plt.imshow(res2,'gray')
plt.title('Disparidade - NCC Gaussiana') # título
plt.colorbar() # barra com os valores de disparidade

disp = res2 # Escolhe o método usado na reconstrução. res1 -> NCC normal, res2 -> NCC Gaussiana
# Escolha da NCC Gaussiana: bordas da caixa mais limpas e menos pontos soltos que a NCC simples

USAR_ROI = False # True para reconstruir só uma parte da imagem

if USAR_ROI:                    
    roi = cv2.selectROI(IL)     # Usuário desenha um retângulo (não funciona no Colab)
    cv2.destroyAllWindows()     # Fecha a janela de seleção
    x0, y0, w, h = roi          # Canto superior esquerdo, largura e altura da ROI
else: 
    x0, y0, w, h = 0, 0, n, m   # Usa a imagem inteira se nao for usar o ROI

# Ignora a borda, onde a janela de correlação sai da imagem
borda = 10                          # Largura da borda descartada (pixels)
x_ini = max(x0, borda)              # Primeira coluna usada
x_fim = min(x0 + w, n - borda)      # Última coluna usada (exclusiva)
y_ini = max(y0, borda)              # Primeira linha usada
y_fim = min(y0 + h, m - borda)      # Ultima linha usada (exclusiva)
# A coluna também precisa ser maior que a disparidade máxima, senão o par fica fora da imagem direita
x_ini = max(x_ini, d_max)           # Garante que (x - d) não fica negativo

# Reconstrução 3D (método do sistema retificado - Aula 10)
K_inv = np.linalg.inv(left_k)       # Inversa da matriz de intrínsecos da câmera esquerda

x3d = []                            # lista das coordenadas X dos pontos 3D
y3d = []                            # lista das coordenadas Y dos pontos 3D
z3d = []                            # lista das coordenadas Z dos pontos 3D
pixel_color = []                    # lista das cores de cada ponto

for y in range(y_ini, y_fim):       # Percorre as linhas da região escolhida
    for x in range(x_ini, x_fim):   # Percorre as colunas da região escolhida
        d = disp[y, x]              # Vê a disparidade do pixel: d = x1 - x2

        # Filter erroneous depths
        if d <= start or d >= start + steps - 1:    # Descarta disparidades no limite da faixa (provável erro)
            continue                                # Pula para o próximo pixel

        # Calculate depths. Remember z = f*sx*b/disp
        z = (fm * bl) / d           # Profundidade: Z = b*f*sx / (x1 - x2)

        # Calculate the other 3D coordinates
        p1 = np.array([x, y, 1.0])  # Pixel na imagem esquerda em coordenadas homogêneas
        P1 = z * (K_inv @ p1)       # Ponto 3D: P1 = Z * K^-1 * p1

        x3d.append(P1[0])           # Guarda X
        y3d.append(P1[1])           # Guarda Y
        z3d.append(P1[2])           # Guarda Z
        pixel_color.append(IL_rgb[y, x])    # Guarda a cor do pixel correspondente

x3d = np.array(x3d)         # Converte a lista em array
y3d = np.array(y3d)         # Mesma coisa
z3d = np.array(z3d)         # De novo
pixel_color = np.asarray(pixel_color)       # Novamente...

print('Pontos reconstruídos:', len(z3d))    # Quantidade de pontos 3D


# Mapa de profundidade Z

mapa_z = np.zeros((m, n))   # Imagem para guardar a profundidade de cada pixel
for y in range(m):          # Percorre as linhas
    for x in range(n):      # Percorre as colunas
        mapa_z[y, x] = bl * fm / disp[y, x]     # Z = b*f*sx / d

plt.figure()                
plt.imshow(mapa_z, 'gray')  # Mostra a profundidade (claro = longe)
plt.title('Profundidade Z (mm)') 
plt.colorbar()              


# Nuvem de pontos colorida

passo = 2 # usa 1 ponto a cada 'passo' para o gráfico não ficar lento

# Plot 3D points with their original colors from the image
fig = plt.figure(figsize=(10,10))
ax = fig.add_subplot(111, projection='3d')
ax.scatter(x3d[::passo], y3d[::passo], z3d[::passo], c=pixel_color[::passo]/255.0)
ax.set_xlabel('X Label')
ax.set_ylabel('Y Label')
ax.set_zlabel('Z Label')
ax.set_xlim(-500, 500) # limites do eixo X (mm)
ax.set_ylim(-500, 500) # limites do eixo Y (mm)
ax.set_zlim(1000, 2000) # limites do eixo Z (mm)
ax.view_init(elev=-75,azim=-90) # vista de frente (parecida com Result01)

# Plot 3D points with their original colors from the image
fig = plt.figure(figsize=(10,10))
ax = fig.add_subplot(111, projection='3d')
ax.scatter(x3d[::passo], y3d[::passo], z3d[::passo], c=pixel_color[::passo]/255.0)
ax.set_xlabel('X Label')
ax.set_ylabel('Y Label')
ax.set_zlabel('Z Label')
ax.set_xlim(-500, 500) # limites do eixo X (mm)
ax.set_ylim(-500, 500) # limites do eixo Y (mm)
ax.set_zlim(1000, 2000) # limites do eixo Z (mm)
ax.view_init(elev=-45,azim=-120) # vista inclinada (parecida com Result02)

# Plot 3D points with their original colors from the image
fig = plt.figure(figsize=(10,10))
ax = fig.add_subplot(111, projection='3d')
ax.scatter(x3d[::passo], y3d[::passo], z3d[::passo], c=pixel_color[::passo]/255.0)
ax.set_xlabel('X Label')
ax.set_ylabel('Y Label')
ax.set_zlabel('Z Label')
ax.set_xlim(-500, 500) # limites do eixo X (mm)
ax.set_ylim(-500, 500) # limites do eixo Y (mm)
ax.set_zlim(1000, 2000) # limites do eixo Z (mm)
ax.view_init(elev=-10,azim=-170) # vista de lado (parecida com Result03)

plt.show() # mostra todas as figuras
