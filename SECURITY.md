# Política de Segurança

## Reportando uma vulnerabilidade

Este repositório é privado e mantido por um único owner. Para reportar uma vulnerabilidade, **não abra uma issue pública**. Contate o mantenedor pelo perfil no GitHub (<https://github.com/wfjajara>) com descrição, passos para reproduzir (sem segredos reais — use valores fictícios) e, se houver, logs ou provas de conceito.

## Versões suportadas

| Versão | Suporte |
|---|---|
| `main` (HEAD) | ✅ correções de segurança |
| branch `mvp/local-prototype` | ✅ correções de segurança (prototipo Python) |
| releases antigas | ❌ |

## Escopo de interesse

- exposição de segredos em código/workflows/artefatos;
- abuso de tokens de Actions;
- bypass de autenticação/autorização ou execução remota de código via entradas não confiáveis;
- quebra do modelo fail-closed do prototipo (efeito externo executado a partir de contexto nao autorizado).

> Nota: o prototipo em `src/agn/` (branch `mvp/local-prototype`) e simulador
> local sintetico: nao acessa rede nem executa tarefas reais por design.
