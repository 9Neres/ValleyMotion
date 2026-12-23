# Mostrar um app de verdade

Leia quando o filme citar um app, marca ou produto existente. Tela e logo reais convencem mais que ícone genérico.

## Regra: citou, mostrou
Antes de animar, sublinhe no roteiro cada app, marca ou objeto concreto e dê a cada um a **imagem real** dele, na tela no instante em que é dito.

| A fala cita | Mostre |
|---|---|
| Um app pelo nome | logo oficial e, se ele for o assunto, a tela real |
| Uma categoria ("plataformas", "MCPs", "integrações", "suas ferramentas") | 4 a 6 logos de apps reais que são exemplo dela |
| Um objeto (termômetro, moeda, chave) | o objeto com volume e material, não um contorno chapado |
| Uma ideia sem objeto ("rápido", "fácil") | ícone neutro ou só o texto |

Ícone genérico (envelope, carrinho, pasta) serve para **tarefa**, não para app.

## Logos oficiais
`python3 <skill>/scripts/logos.py supabase vercel github clickup notion gmail --sai logos` grava os SVG. `--buscar nome` lista o que existe. Se faltar, capture o ícone na loja do app.
- Escolha apps **verdadeiros para a frase**: se a fala é sobre MCP, use só apps que tenham servidor MCP. Na dúvida, confirme antes.
- Use primeiro os que o usuário citou. Complete com conhecidos do público geral (Gmail, Notion) e diga na entrega quais você escolheu.
- Símbolo num cartão branco (cerca de 210 px, cantos de 25%, logo de 100 px) com o **nome embaixo**: muita gente não reconhece só o símbolo. O cartão branco também resolve logos pretos em fundo escuro.
- Não recolora, não distorça e não anime partes do logo. Mova o cartão inteiro.

**Cena de conexão (MCP, integrações):** um círculo na cor de destaque no centro, 6 cartões em volta, linhas pontilhadas. Os cartões entram um a um, 0,14 s entre eles, tom do `pop` subindo. Depois, pontos correm de cada app até o centro (som `data`) e o centro vira a palavra-chave quando ela é dita (`punch`).

## Onde achar, nesta ordem
1. Material do usuário (gravação de tela, prints).
2. Página de lançamento e imprensa da empresa.
3. Loja: App Store e Google Play têm telas em alta e já montadas. As duas costumam ter telas diferentes: veja ambas.

Escolha a tela que **prova a frase dita**, não a mais bonita. Se a voz diz "equipe de robôs", procure a lista de robôs.

## Capturar em alta
- Na nuvem, o terminal normalmente não baixa de sites. Abra a imagem no navegador e capture: a captura chega como arquivo no ambiente.
- Imagem vertical em janela horizontal: gire 90° por CSS para ocupar a largura toda e capture em duas metades com zoom. Depois junte e gire de volta. Dobra a resolução.
- Tire o cursor da área antes de capturar.
- Play Store e App Store aceitam tamanho no fim do endereço da imagem (`=w1290-h2796`, `/1290x2796.webp`).

## Separar em camadas
Uma tela chapada parece print; em camadas, parece produção.
- **Aparelho:** recorte com a moldura e use `phone3(pai,{front,back})`. Girar 180° troca a tela no meio do giro.
- **Linha ou cartão importante:** recorte, amplie e solte para a frente enquanto o aparelho recua e desfoca.
- **Personagens e ícones chapados:** remova o fundo por preenchimento a partir dos cantos, em 4x, e reduza. Contraia a borda 2-3 px para não sobrar halo claro.
- **Fundo preto puro:** `mix-blend-mode:screen` ou o mesmo preto na cena, sem recortar.
- Buraco deixado pela camada solta: pinte com a cor do painel.

## Coreografia que funcionou
1. Aparelho sobe girando (-75° → -20°, 0,7 s) com a tela inicial.
2. Gira meia-volta na palavra-chave e revela a tela que prova.
3. Elementos saltam de dentro em arco, 0,09 s entre eles, tom do `pop` subindo.
4. Aparelho recua e desfoca; o cartão da prova vem à frente e **para** por 1,5 s ou mais.
5. Um cursor ou toque aciona o botão, e o clique causa a próxima cena.

Um disco na cor de destaque atrás do aparelho dá contraste e pode ser o elemento sobrevivente.

## Limites
- Não redesenhe logo nem personagem de marca: use a imagem oficial, sem alterar, ou um ícone neutro.
- Não mude o que a tela diz nem invente função. Interface sua, em português, não pode passar por tela oficial: avise na entrega.
- Evite telas com rosto de pessoa real ou dado pessoal.
- As imagens são das empresas. Diga ao usuário que você não garante a permissão, sobretudo para anúncio pago.
- Preço muda: confirme na data, ponha "a partir de" quando houver planos e a data na legenda do post.
