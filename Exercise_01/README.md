# Exercise 01 – Movimento de corpo rígido e modelo de projeção perspectiva

Interface gráfica que posiciona uma câmera virtual no espaço e mostra a imagem que ela forma de um objeto 3D carregado de um arquivo **STL**, usando transformações homogêneas e o modelo de projeção perspectiva (câmera pinhole).

## Arquivos

| Arquivo | Descrição |
|---|---|
| `assignment01.py` | Script principal: interface (PyQt5), movimentação da câmera e projeção do objeto |
| `requirements.txt` | Versões das bibliotecas usadas |
| `mario.STL`, `link_zelda.STL`, `megaman.STL`, `donkey_kong.STL` | Modelos 3D de exemplo |

## O que o script faz

1. **Abre um seletor de arquivo** assim que a janela aparece, para escolher o modelo STL. O botão **Abrir STL** troca o modelo depois.
2. **Mostra a cena 3D** (objeto, referencial do mundo e referencial da câmera) e, ao lado, a **imagem 2D** formada pela câmera.
3. **Move a câmera em relação ao referencial do mundo** (painel *Ref mundo*). A rotação em torno dos eixos do mundo é aplicada primeiro e a translação depois, multiplicando pela esquerda:

   ```
   cam = T · Rz · Ry · Rx · cam
   ```

4. **Move a câmera em relação ao seu próprio referencial** (painel *Ref camera*). Translação e rotações em x, y e z nos eixos da câmera, multiplicando pela direita:

   ```
   cam = cam · T · Rx · Ry · Rz
   ```

5. **Altera os parâmetros intrínsecos** (painel *params instr*) e imprime a nova matriz K no terminal.
6. **Projeta o objeto na imagem**, passando os pontos do mundo para o referencial da câmera e aplicando K:

   ```
   P_cam = cam⁻¹ · P_mundo
   p     = K · P_cam / Z
   ```

   Só são desenhados os triângulos que estão inteiramente na frente da câmera (Z > 0).

## Parâmetros iniciais da câmera

| Parâmetro | Valor |
|---|---|
| Posição | (0, −100, 50), girada −90° em torno de x (olhando para o objeto) |
| Resolução da imagem | 1280 × 720 px |
| Tamanho do sensor (CCD) | 36 × 24 mm |
| Distância focal | 50 mm |
| sθ (skew) | 0 |
| Ponto principal (ox, oy) | Centro da imagem |

A matriz intrínseca é montada como:

```
K = | f·Nx/ccd_x   sθ           ox |
    | 0            f·Ny/ccd_y   oy |
    | 0            0            1  |
```

## Como usar a interface

- Preencha os campos desejados e clique em **Atualizar** no painel correspondente.
- Nos painéis de movimento, os valores são **incrementais**: cada clique move a câmera a partir da posição atual. Os ângulos são em graus.
- Campo vazio vale 0 nos painéis de movimento e mantém o valor atual no painel de parâmetros intrínsecos.
- Vírgula e ponto são aceitos como separador decimal.
- **Reset** volta a câmera e os parâmetros intrínsecos aos valores iniciais e limpa os campos.

## Requisitos

- Python 3.8 ou superior
- Bibliotecas: `numpy`, `matplotlib`, `numpy-stl`, `PyQt5` (versões em `requirements.txt`)

> O pacote se chama `numpy-stl`, mas é importado como `stl`. Não instale o pacote `stl`, que é outro.

## Como rodar

Todos os comandos devem ser executados dentro da pasta `Exercise_01`.

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python assignment01.py
```

> Se o comando `python` não for encontrado, use `py` no lugar.
> Se o PowerShell bloquear a ativação do venv, rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python assignment01.py
```

## Saída esperada

Abre uma janela de 1280 × 720 com:

| Área | Conteúdo |
|---|---|
| Topo | Painéis *Ref mundo*, *Ref camera* e *params instr* |
| Esquerda | Imagem 2D com a projeção do objeto em azul (origem no canto superior esquerdo) |
| Direita | Cena 3D com o objeto, o referencial do mundo na origem e o referencial da câmera (x vermelho, y verde, z azul) |
| Base | Botões **Reset** e **Abrir STL** |

O gráfico 3D pode ser girado com o mouse, e o ângulo de visão é mantido entre as atualizações.

## Créditos

- Estrutura da interface: material da disciplina de Visão Computacional (Profa. Raquel Frizera Vassallo).
- Autores: Fernanda Coutinho Corrêa Calazans e Augusto Lopes Zanotelli.
