# Exercise 04 – Reconstrução 3D densa a partir de um sistema estéreo retificado

Reconstrução 3D de uma caixa a partir de um par de imagens estéreo retificadas, usando mapa de disparidade por **NCC (Normalized Cross-Correlation)** e o método de reconstrução para sistemas retificados apresentado na Aula 10 da disciplina de Visão Computacional.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `reconstrucao_caixa.py` | Script principal: calcula a disparidade, reconstrói os pontos 3D e plota a nuvem de pontos |
| `left.ppm` | Imagem da câmera esquerda (retificada) |
| `right.ppm` | Imagem da câmera direita (retificada) |

## O que o script faz

1. **Lê as imagens e os parâmetros de calibração** (distância focal, ponto principal e baseline do sistema).
2. **Define a faixa de busca da disparidade** a partir de uma faixa de profundidade da cena, usando `d = b·f / Z`.
3. **Calcula o mapa de disparidade** com dois métodos de *plane sweeping*:
   - NCC simples (janela uniforme);
   - NCC com vizinhança ponderada por gaussiana (método usado na reconstrução).
4. **Reconstrói cada pixel em 3D** pelo método do sistema retificado:

   ```
   Z  = b·f·sx / (x1 − x2)
   P1 = Z · K⁻¹ · p1
   ```

   Pixels com disparidade no limite da faixa de busca e pixels da borda da imagem são descartados.
5. **Plota a nuvem de pontos**, colorindo cada ponto com a cor do pixel correspondente na imagem esquerda.

## Parâmetros de calibração

| Parâmetro | Valor |
|---|---|
| Distância focal (f·sx) | 403.657593 px |
| Ponto principal (cx, cy) | (161.644318, 124.202080) px |
| Baseline (b) | 119.929 mm |
| Rotação entre câmeras | Identidade (sistema retificado) |

## Requisitos

- Python 3.8 ou superior
- Bibliotecas: `numpy`, `opencv-python`, `matplotlib`, `scipy`

## Como rodar

Todos os comandos devem ser executados dentro da pasta `Exercise_04`, junto com as imagens `left.ppm` e `right.ppm`.

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install numpy opencv-python matplotlib scipy
python reconstrucao_caixa.py
```

> Se o comando `python` não for encontrado, use `py` no lugar.
> Se o PowerShell bloquear a ativação do venv, rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install numpy opencv-python matplotlib scipy
python reconstrucao_caixa.py
```

## Saída esperada

No terminal, além dos parâmetros de calibração:

```
Disparidades testadas: de 24 até 49
Pontos reconstruídos: 49418
```

Ao final da execução, abrem 7 janelas:

| Janela | Conteúdo |
|---|---|
| 1 | Imagens esquerda e direita |
| 2 | Mapa de disparidade – NCC simples |
| 3 | Mapa de disparidade – NCC gaussiana |
| 4 | Mapa de profundidade Z (mm) |
| 5 a 7 | Nuvem de pontos 3D colorida, vista de três ângulos diferentes |

Nos mapas de disparidade, tons mais claros indicam pontos **mais próximos** da câmera. No mapa de profundidade é o contrário: tons mais claros indicam pontos **mais distantes**. Os gráficos 3D podem ser girados com o mouse.

## Região de interesse (opcional)

Para reconstruir apenas uma parte da imagem, altere no código:

```python
USAR_ROI = True
```

Ao rodar, uma janela do OpenCV abre: desenhe o retângulo sobre a região desejada e pressione **Enter**. Essa opção usa `cv2.selectROI` e não funciona no Google Colab.

## Créditos

- Rotinas de disparidade `plane_sweep_ncc` e `plane_sweep_gauss` e dados de calibração: material da disciplina de Visão Computacional (Profa. Raquel Frizera Vassallo), baseado em *Programming Computer Vision with Python*, de Jan Erik Solem.
- Método de reconstrução: Aula 10 – *3D Reconstruction from Rectified Systems*.
