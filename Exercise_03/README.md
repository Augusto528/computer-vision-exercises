# Exercise 03 – Geometria epipolar e reconstrução 3D de esqueletos em múltiplas câmeras

Reconstrução 3D de esqueletos humanos vistos por quatro câmeras calibradas. Os esqueletos 2D de cada câmera são associados entre si com **geometria epipolar** (matriz fundamental obtida da calibração) e depois **triangulados** usando todas as vistas ao mesmo tempo.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `assignment03.py` | Script principal: calcula as matrizes fundamentais, associa os esqueletos entre as câmeras, desenha as retas epipolares e reconstrói os esqueletos em 3D |
| `calibrations/0.json` a `3.json` | Calibração de cada câmera: matriz intrínseca K, coeficientes de distorção, matriz extrínseca 4×4 e resolução |
| `captures/camera_0_clean.jpg` a `camera_3_clean.jpg` | Imagem capturada por cada câmera |
| `captures/skeletons_2d.json` | Juntas 2D (17 pontos, padrão COCO) de cada esqueleto detectado em cada câmera |

## O que o script faz

1. **Lê a calibração e os esqueletos 2D** das quatro câmeras. A câmera **2** é a referência e as câmeras **0, 1 e 3** são comparadas com ela.
2. **Calcula a matriz fundamental** entre a câmera de referência e cada uma das outras a partir dos parâmetros de calibração:

   ```
   R = R2 · R1ᵀ
   t = t2 − R · t1
   E = [t]× · R
   F = K2⁻ᵀ · E · K1⁻¹
   ```

3. **Associa os esqueletos entre as câmeras.** Cada junta do esqueleto de referência gera uma reta epipolar na outra câmera. O custo entre dois esqueletos é a distância média de cada junta até a reta epipolar da junta correspondente. Cada esqueleto de referência é associado ao esqueleto de menor custo, e os esqueletos das outras câmeras são reordenados para seguir a mesma ordem da referência.
4. **Mostra as quatro imagens** com os esqueletos 2D numerados e as retas epipolares das juntas da câmera de referência desenhadas nas outras câmeras.
5. **Triangula cada junta usando as quatro câmeras.** Para N câmeras, monta-se o sistema `[P_i | … −x_i …]` com incógnitas `[X, Y, Z, W, λ1, …, λN]` e resolve-se por SVD. São usadas só as câmeras em que a junta foi detectada.
6. **Calcula o erro médio de reprojeção** de cada esqueleto e **plota os esqueletos 3D**.

## Dados das câmeras

| Parâmetro | Valor |
|---|---|
| Número de câmeras | 4 (referência: câmera 2) |
| Resolução | 1288 × 728 px |
| Esqueletos por câmera | 2 |
| Juntas por esqueleto | 17 (nariz, olhos, orelhas, ombros, cotovelos, punhos, quadris, joelhos e tornozelos) |
| Matriz de projeção | P = K · [R \| t], com [R \| t] lido da matriz extrínseca |

Os coeficientes de distorção estão nos arquivos de calibração, mas não são usados no cálculo.

## Requisitos

- Python 3.8 ou superior
- Bibliotecas: `numpy`, `opencv-python`, `matplotlib`
- Tkinter, porque o script usa o backend `TkAgg` do matplotlib. No Windows ele vem com o Python. No Linux pode ser preciso instalar (`sudo apt install python3-tk`).

## Como rodar

Todos os comandos devem ser executados dentro da pasta `Exercise_03`, porque o script lê `./calibrations/` e `./captures/` com caminhos relativos.

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install numpy opencv-python matplotlib
python assignment03.py
```

> Se o comando `python` não for encontrado, use `py` no lugar.
> Se o PowerShell bloquear a ativação do venv, rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install numpy opencv-python matplotlib
python assignment03.py
```

## Saída esperada

No terminal, as distâncias epipolares médias e a associação dos esqueletos:

```
Câmera 2 -> câmera 0
   skel 0 (ref): distâncias = [  0.   161.81]
   skel 1 (ref): distâncias = [238.67   0.  ]
   skel 0 da câmera 2 <-> skel 0 da câmera 0
   skel 1 da câmera 2 <-> skel 1 da câmera 0
Câmera 2 -> câmera 1
   skel 0 (ref): distâncias = [182.28   0.  ]
   skel 1 (ref): distâncias = [  0.  212.7]
   skel 0 da câmera 2 <-> skel 1 da câmera 1
   skel 1 da câmera 2 <-> skel 0 da câmera 1
Câmera 2 -> câmera 3
   skel 0 (ref): distâncias = [71.58  0.  ]
   skel 1 (ref): distâncias = [  0.   105.31]
   skel 0 da câmera 2 <-> skel 1 da câmera 3
   skel 1 da câmera 2 <-> skel 0 da câmera 3
Esqueleto 0: erro médio de reprojeção = 0.0049 px
Esqueleto 1: erro médio de reprojeção = 0.0050 px
```

As janelas abrem uma de cada vez. A segunda aparece depois que a primeira é fechada:

| Janela | Conteúdo |
|---|---|
| 1 | As quatro câmeras com os esqueletos 2D (já com a mesma numeração em todas) e as retas epipolares das juntas da câmera 2 |
| 2 | Os dois esqueletos reconstruídos em 3D (azul e verde), em metros |

Nas outras câmeras, cada junta do esqueleto deve ficar sobre a reta epipolar de mesma cor. O gráfico 3D pode ser girado com o mouse.

## Créditos

- Leitura da calibração e dos esqueletos, metadados das juntas e rotinas de desenho: material da disciplina de Visão Computacional (Profa. Raquel Frizera Vassallo).
- Matriz antissimétrica e triangulação: adaptadas dos exercícios feitos em sala (*sparse reconstruction* e *calibrated triangulation*). A triangulação foi estendida de duas para N câmeras.