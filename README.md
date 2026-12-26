# Colorímetro por Foto (colorimetro-foto)

Abrir no navegador: [mborille.github.io/colorimetro-foto/colorimetro-foto.html](https://mborille.github.io/colorimetro-foto/colorimetro-foto.html)

**In English:** [mborille.github.io/colorimetro-foto/en/](https://mborille.github.io/colorimetro-foto/en/). A colorimeter that runs in the browser. Take a photo with an 18% gray card in the frame, mark the card and the tooth (or anything else), and get CIELAB (D65) plus the CIEDE2000 distance to another color, ideally one in the same photo. The photo never leaves your device. The Python module does the same math for batches of photos. MIT license.

Versão arquivada e citável: [DOI 10.6084/m9.figshare.34702197](https://doi.org/10.6084/m9.figshare.34702197)

Estima a cor do dente (CIELAB, D65) a partir de uma foto com cartão cinza 18% na mesma cena e calcula o ΔE00 contra uma cor desejada.

## Documentação técnica e citação / Technical documentation and citation

- **Página oficial / Official project page:** [Acessar / Open](https://www.lentedecontatodental.poa.br/colorimetro-foto/)
- **Preprint técnico / Technical preprint (Zenodo):** [DOI 10.5281/zenodo.25636736](https://doi.org/10.5281/zenodo.25636736)
- **Software arquivado / Archived software (Figshare):** [DOI 10.6084/m9.figshare.34702197](https://doi.org/10.6084/m9.figshare.34702197)

Use o DOI do software para citar o programa e o DOI do preprint para citar seu texto descritivo. O preprint está em acesso aberto (CC BY 4.0), não foi revisado por pares e não demonstra validação clínica.

## Arquivos

- `colorimetro-foto.html`: app de um arquivo só. Abra no navegador (computador ou celular). A foto não sai do aparelho.
- `en/index.html`: o mesmo app em inglês.
- `colorimetro_foto.py`: mesma matemática em Python (numpy e Pillow), para lote de fotos e estudos.
- `test_colorimetro_foto.py`: testes com os vetores oficiais do CIEDE2000 (Sharma, Wu e Dalal, 2005) e com fotos sintéticas (luz colorida, Display P3 e foto girada).

## Método

1. A foto é convertida do perfil de cor do arquivo para sRGB (o iPhone grava em Display P3) e daí para RGB linear.
2. A média aparada do cartão (por padrão 10% de cada ponta de luminância) define um ganho por canal que leva o cartão a um cinza neutro com luminância igual à refletância nominal (0,18). Isso corrige balanço de branco e exposição de uma vez.
3. O mesmo ganho é aplicado ao dente. Em seguida: XYZ (D65, 2 graus) e CIELAB.
4. O ΔE00 usa CIEDE2000. Limiares de Paravina et al., J Esthet Restor Dent 2015;27 Suppl 1:S1-9: 0,8 (perceptibilidade) e 1,8 (aceitabilidade), 50:50.

O app e o Python dão o mesmo L*a*b* (diferença da ordem de 1e-11 na mesma imagem).

## Uso em Python

```
python colorimetro_foto.py foto.jpg --cartao 80,130,140,140 --dente 330,130,140,140 --alvo 72,3,20 --caso "Caso 014" --elemento 11 --csv medicoes.csv
```

As caixas são x, y, largura, altura em pixels da imagem. Várias fotos com as mesmas caixas podem ser passadas de uma vez.

## Limites (declarar em qualquer publicação)

É um estimador por câmera. Curva de tons do JPEG, perfil de cor, reflexo especular e luz desigual entre cartão e dente limitam a exatidão. Valide contra um espectrofotômetro antes de usar os números como dado de pesquisa. O programa não traz coordenadas de nenhuma escala comercial: a cor-alvo é digitada, lida de uma tabela no formato shade-table do dentcolor ou marcada na própria foto.

Licença MIT.

## Verificação

`python test_colorimetro_foto.py` (com `PYTHONPATH=.`) roda seis testes: onze vetores de referência do CIEDE2000 (Sharma, Wu e Dalal, 2005), ida e volta CIELAB e sRGB, recuperação de cor em foto sintética sob quatro condições de luz, o alerta de cartão estourado, foto em Display P3 e orientação EXIF. Na mesma imagem, o app e o módulo Python concordam no L*a*b* até a ordem de 1e-11.

## Versões

- 0.2.0: o módulo Python passou a respeitar o perfil de cor e a orientação EXIF da foto. Na 0.1.0, uma foto de iPhone em Display P3 era lida como sRGB e a cor do dente saía com erro de cerca de 1,6 (ΔE00). O app no navegador já convertia e não tinha esse erro. App também em inglês.
- 0.1.0: primeira versão.

## Como citar

Veja `CITATION.cff`.
