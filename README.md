# autonomous-genesis-network

## Validacao local do I5 (Windows)

Na raiz do repositorio, execute `RUN-I5.bat` (duplo clique ou pelo CMD).

O executor:
- exige a branch `mvp/local-prototype`;
- interrompe se houver alteracoes locais nao commitadas;
- atualiza somente por fast-forward com `origin/mvp/local-prototype`;
- verifica Git e Python 3.14;
- executa `py -3.14 -m unittest discover -s tests -v`;
- preserva a saida completa em um arquivo exclusivo na pasta temporaria do Windows e mostra o caminho.

O executor nao troca de branch, nao faz commit, push, merge, deploy nem executa efeitos externos. Um codigo de saida zero indica que o comando terminou sem falhas; testes ignorados continuam identificados como ignorados no relatorio.
