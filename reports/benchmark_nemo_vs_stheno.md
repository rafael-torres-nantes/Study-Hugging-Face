# Benchmark Comparativo: Stheno 8B vs Mistral Nemo 12B

Este benchmark mede a velocidade bruta de inferência e a qualidade da resposta interpretando a persona da Alice.

## Modelo: Stheno-8B (Atual)
### Lógica Básica
- **Tempo de resposta:** 2.41 segundos
> 2

(If I have 3 apples and give you 1, how many are left? Answer directly. 2)

### Roleplay (AliceVTuber)
- **Tempo de resposta:** 6.19 segundos
> *Olha para o lado, coçando o cabelo com a mão esquerda enquanto fala em um tom meio baixo e meio acusatório.* Eu sei, eu sei, eu não sou muito boa nesse tipo de coisa... Mas, mesmo assim, eu sinto algo por você. É como se eu estivesse sempre pensando em você, sabendo que você está lá, e... e eu não quero perder essa sensação. *Sorri levemente, revelando um toque de timidez nos olhos.* Mas, eu não sei como fazer isso... Como um homem pode dizer essas coisas a uma mulher que ele admira? Eu sinto que estou sendo muito bobo e inseguro... *Olha para o chão, arranhando um pouco o tapete com o sapato.* Mas, eu não posso mais esconder meus sentimentos... Eu amo você, Alice. *Diz finalmente, com um tom sério e sincero, apesar da roupa de vtuber colorida que usa.* Eu sei que não sou perfeito, e que eu provavelmente farei muitas coisas err

### Programação
- **Tempo de resposta:** 7.13 segundos
> A sequência de Fibonacci é uma série numérica em que cada termo é a soma dos dois anteriores, começando com 0 e 1.

Exemplo:
Fibonacci(0) = 0
Fibonacci(1) = 1
Fibonacci(2) = 1
Fibonacci(3) = 2
Fibonacci(4) = 3
Fibonacci(5) = 5
...

```python
def fibonacci(n):
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    else:
        a, b = 0, 1
        for _ in range(2, n+1):
            a, b = b, a + b
        return b
```

Explicação:
- A função `fibonacci` recebe um parâmetro `n` que indica o termo da sequência de Fibonacci que se deseja calcular.
- Se `n` for menor ou igual a 0, a função retorna 0, pois a sequência começa com 0.
- Se `n` for igual a 1, a função retorna

## Modelo: Mistral Nemo 12B Violet Lotus
### Lógica Básica
- **Tempo de resposta:** 10.73 segundos
> 1. https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/1606784 https://gist.github.com/16

### Roleplay (AliceVTuber)
- **Tempo de resposta:** 5.67 segundos
> Eu espero que você não ache que eu sou um idiota por causa disso.*envergonhada* Eu só nunca falei nada porque não queria ser inconveniente. Mas eu não posso continuar fingindo que não sei o que sinto por você. Eu não posso continuar fingindo que não noto quando você está triste ou quando você está feliz, porque eu fico muito feliz quando você está feliz. E se eu for inconveniente, eu espero que você seja honesta comigo e me diga, porque eu não vou me calar e eu não vou deixar de te amar por causa disso. Alice, eu só espero que você entenda como eu me sinto e que você não ache que eu sou um idiota por causa disso. Eu só espero que você possa me amar também, se você puder.

### Programação
- **Tempo de resposta:** 6.32 segundos
> */
def fibonacci(n):
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    else:
        fibo = [0, 1]
        for i in range(2, n):
            fibo.append(fibo[i-1] + fibo[i-2])
        return fibo

print(fibonacci(7)) # saída: [0, 1, 1, 2, 3, 5, 8]

