# Clareza — compilador didático em português

Clareza traduz uma pequena linguagem de programação em português para Python.
O objetivo é facilitar a escrita de algoritmos de cálculo, decisão e repetição
e tornar visíveis as etapas de um compilador. O exemplo principal calcula uma
meta semanal de estudos e imprime o planejamento diário.

É um compilador fonte a fonte (transpilador): o resultado é um arquivo Python
independente. Ele não gera código de máquina. Compilar e executar são ações separadas.

## Executar

Requisito: Python 3.10 ou superior. Sem bibliotecas externas.
Abra o terminal na pasta que contém `compilar.py`:

```sh
python compilar.py exemplos/estudos.cla -o build/estudos.py
python build/estudos.py
```

No Windows, se `python` não estiver disponível, tente `py`.

Saída esperada:

```text
Planejamento de estudos
Total de horas: 10
Meta atingida!
Dia 1 - horas: 2
Dia 2 - horas: 2
Dia 3 - horas: 2
Dia 4 - horas: 2
Dia 5 - horas: 2
```

Para visualizar as estruturas internas:

```sh
python compilar.py exemplos/estudos.cla -o build/estudos.py --tokens --arvore --simbolos
python -m unittest discover -s tests -v
```

## Critérios da atividade

| Critério | Implementação | Evidência na apresentação |
|---|---|---|
| Análise léxica | `clareza/lexer.py` | `--tokens`, erro com `@` |
| Análise sintática | `clareza/parser.py` | `--arvore`, erro sem `;` |
| Análise semântica | `clareza/semantic.py` | Rejeição de texto atribuído a número |
| Tabela de símbolos | `Symbol` e `Analyzer` | `--simbolos`, tipos e escopos |
| Geração de código | `clareza/codegen.py` | Abrir e executar o `.py` gerado |
| Objetivo | Linguagem didática para algoritmos | Demonstração do planejamento de estudos |

## Como as etapas se conectam

```text
Código .cla → tokens → árvore sintática (AST)
            → análise semântica + tabela de símbolos → código .py
```

1. O léxico percorre toda a entrada e registra categoria, lexema, linha e coluna.
2. O parser verifica a gramática e constrói a AST. A precedência garante que
   `2 + 3 * 4` represente `2 + (3 * 4)`.
3. O semântico percorre a AST, registra declarações e valida referências e tipos.
4. O gerador percorre a árvore validada e emite comandos Python indentados.

O ponto de integração é `compile_source`, em `compilar.py`. A compilação para no
primeiro erro e a mensagem informa a fase, a linha e a coluna. Só uma análise
bem-sucedida produz saída. Se o destino já existir e houver erro, sua versão
anterior permanece no disco; não a confunda com uma compilação nova.

## Linguagem

```text
var nome: texto = "Ana";
var horas: numero = 2.5;
var aprovado: logico = horas >= 2;
se (aprovado) {
    mostre(nome, "atingiu a meta");
} senao {
    mostre("Continue estudando");
}
enquanto (horas < 5) {
    horas = horas + 1;
}
```

- Tipos: `numero`, `texto` e `logico`. Toda declaração exige inicialização.
- Identificadores: letras ASCII, `_` e dígitos, sem dígito inicial. Maiúsculas
  e minúsculas são diferentes. Textos e comentários aceitam Unicode.
- Números: inteiros e decimais com ponto. Negativos usam o operador unário `-`.
- Textos: aspas duplas; escapes `\n`, `\r`, `\t`, `\"` e `\\`.
- Comentários: de `//` até o final da linha.
- Operadores numéricos: `+`, `-`, `*`, `/`, `%`. `/` faz divisão real.
- `+` também concatena dois textos, sem conversão implícita.
- Comparações de ordem: `<`, `<=`, `>`, `>=`, apenas entre números.
- Igualdade: `==`, `!=`, entre valores do mesmo tipo.
- Lógica: `e`, `ou`, `nao`, apenas com lógicos. `e` e `ou` usam curto-circuito.
- Impressão: `mostre(expressao, ...)`, com pelo menos um argumento.
  Valores lógicos são impressos como `True` e `False`, conforme o Python.

Precedência, da menor para a maior: `ou`; `e`; `== !=`; `< <= > >=`;
`+ -`; `* / %`; unários `- nao`; parênteses. Comparações encadeadas como
`1 < 2 < 3` não são aceitas: use `1 < 2 e 2 < 3`.

### Escopos e símbolos

Cada bloco de `se`, `senao` ou `enquanto` cria um escopo léxico.
Uma variável local pode ocultar uma externa, mas não pode ser declarada duas
vezes no mesmo escopo. A busca começa no escopo mais interno.
Uma variável declarada em um bloco não pode ser usada fora dele.

A tabela guarda nome, tipo, identificador de escopo, linha da declaração e nome
gerado. Cada declaração recebe um nome Python exclusivo, como `v_0_dias`.
Isso preserva escopos de bloco que Python não possui e evita colisões com nomes
como `print` e `class`. A inicialização é analisada antes de inserir a declaração:
`var x: numero = x;` só é válida se houver um `x` externo já declarado.

## Demonstrações de erros

Execute separadamente; cada comando deve terminar com código de saída 1:

```sh
python compilar.py exemplos/erro_lexico.cla
python compilar.py exemplos/erro_sintatico.cla
python compilar.py exemplos/erro_semantico.cla
```

## Limites do projeto

Não há funções, vetores, entrada pelo teclado, otimizações ou recuperação de
múltiplos erros. Divisão por zero e laços infinitos são problemas de execução,
não detectados estaticamente. A representação numérica segue inteiros e floats
do Python e, portanto, decimais podem ter arredondamento binário. O compilador
foi pensado para programas didáticos pequenos, sem proteção contra entradas
extremamente grandes ou profundamente aninhadas.

## Referência e autoria

O enunciado indica a [lista de ideias do curso de compiladores de Daniel
Lucrédio](https://github.com/dlucredio/cursocompiladores/tree/master/projetos).
Ela foi consultada como contexto; nenhum código dos projetos foi copiado.
Esta implementação foi preparada com assistência de IA para esta atividade.
Antes da entrega, estude, adapte e teste o código e observe as regras da
instituição para declarar essa assistência. Não atribua a si um processo de
desenvolvimento que não realizou.

## Entrega

Consulte `docs/ROTEIRO_VIDEO.md` para uma demonstração de aproximadamente
6–8 minutos e `docs/ENTREGA.md` para publicar o repositório e conferir a entrega.
O vídeo gravado e a URL real do GitHub ainda precisam ser providenciados.
