# Exercise 02 – Estimação de homografia com DLT normalizado e RANSAC

Estimação da homografia entre duas imagens usando o algoritmo **DLT normalizado** (*Direct Linear Transformation*) dentro de um **RANSAC**, com pontos correspondentes obtidos por SIFT. A homografia estimada é usada para projetar a primeira imagem sobre a segunda.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `assingment02.py` | Script principal: normalização, DLT, RANSAC e exemplo de aplicação |
| `box.jpg` | Imagem de referência (objeto procurado) |
| `photo01a.jpg` | Imagem onde o objeto aparece |
| Demais `.jpg` | Outros pares de imagens para teste (book, comics, minions, monalisa, outdoors, table…) |

## O que o script faz

1. **Detecta e associa pontos de interesse** entre as duas imagens:
   - pontos e descritores com SIFT;
   - associação com FLANN (k = 2);
   - filtro pelo teste de razão de Lowe (0,75).
2. **Normaliza os pontos** de cada imagem: leva o centroide para a origem e escala para que a distância média até ela seja √2.
3. **Estima a homografia com DLT normalizado**: cada par de pontos gera duas linhas da matriz A, a solução é o último vetor singular da SVD de A e a homografia é desnormalizada por:

   ```
   H = T2⁻¹ · Ĥ · T1
   ```

4. **Remove os outliers com RANSAC**:
   - sorteia 4 pares de pontos e estima uma homografia candidata;
   - conta como inliers os pares com erro de reprojeção menor que o limiar;
   - quando acha mais inliers, atualiza o número de iterações necessário:

     ```
     N = log(1 − p) / log(1 − wˢ)
     ```

   - no fim, reestima a homografia com todos os inliers.
5. **Aplica a homografia** com `cv.warpPerspective` e mostra o resultado.

## Parâmetros

| Parâmetro | Valor | Descrição |
|---|---:|---|
| `dis_threshold` | 5.0 px | Distância máxima de reprojeção para um inlier |
| `N` | 2000 | Número máximo de iterações do RANSAC |
| `s` | 4 | Pares de pontos por amostra |
| `confianca` | 0.99 | Confiança usada para atualizar o número de iterações |
| `MIN_MATCH_COUNT` | 10 | Mínimo de associações para estimar a homografia |
| Razão de Lowe | 0.75 | Filtro das associações do FLANN |

## Requisitos

- Python 3.8 ou superior
- Bibliotecas: `numpy`, `opencv-python`, `matplotlib`
- OpenCV 4.4 ou mais novo, que já inclui o SIFT (`cv.SIFT_create()`) sem o módulo contrib

## Como rodar

Todos os comandos devem ser executados dentro da pasta `Exercise_02`, junto com as imagens.

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install numpy opencv-python matplotlib
python assingment02.py
```

> Se o comando `python` não for encontrado, use `py` no lugar.
> Se o PowerShell bloquear a ativação do venv, rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install numpy opencv-python matplotlib
python assingment02.py
```

Para testar outro par, troque os nomes das imagens nas linhas com `cv.imread` no final do script.

## Saída esperada

Abre uma janela com quatro imagens:

| Posição | Conteúdo |
|---|---|
| Superior esquerda | Associações SIFT aceitas entre as duas imagens (em verde) |
| Superior direita | Primeira imagem (`box.jpg`) |
| Inferior esquerda | Segunda imagem (`photo01a.jpg`) |
| Inferior direita | Primeira imagem após a homografia, alinhada com o objeto na segunda |

Se houver menos de 10 associações, o terminal mostra `Not enough matches are found - x/10`.

## Créditos

- Exemplo de aplicação (SIFT, FLANN e exibição): material da disciplina de Visão Computacional (Profa. Raquel Frizera Vassallo).
- Autores: [Augusto Lopes Zanotelli](https://github.com/Augusto528) e [Fernanda Coutinho Correa Calazans](https://github.com/Ferncout).