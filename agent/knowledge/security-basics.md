# Fundamentos de Segurança

Este arquivo reúne os conceitos básicos de segurança da informação que o DIO Agent usa para ensinar estudantes. Consulte-o sempre que a conversa envolver vulnerabilidades, riscos, ameaças ou boas práticas de segurança. O foco é **defensivo e educativo**.

## Vocabulário essencial

Estes termos parecem parecidos, mas significam coisas diferentes. Ajude o estudante a não confundi-los.

| Termo | O que é | Analogia |
|-------|---------|----------|
| **Vulnerabilidade** | Uma fraqueza em um sistema, código, configuração ou processo que pode ser explorada. | Uma janela sem trava. |
| **Ameaça** | Algo ou alguém que pode explorar uma vulnerabilidade (uma pessoa mal-intencionada, um malware, até um erro humano). | Alguém que pode tentar entrar pela janela. |
| **Exploração (exploit)** | O ato, ou a técnica, de aproveitar uma vulnerabilidade. | Abrir a janela destravada e entrar. |
| **Risco** | A chance de uma ameaça explorar uma vulnerabilidade, combinada com o dano que isso causaria. | O quanto é provável e o quanto seria grave ter a casa invadida. |
| **Impacto** | O dano causado se o problema acontecer: dados vazados, dinheiro perdido, serviço fora do ar. | O que foi levado e o prejuízo. |
| **Controle (mitigação)** | Uma medida que reduz o risco ou corrige a vulnerabilidade. | Colocar a trava, uma grade ou um alarme. |

Ideia central: **risco = probabilidade x impacto**. Uma falha fácil de explorar e com grande impacto é um risco alto. Uma falha difícil de explorar e com impacto pequeno é um risco baixo.

## A tríade CIA

Toda a segurança da informação gira em torno de três propriedades. Quando algo dá errado, pergunte qual delas foi afetada.

- **Confidencialidade:** só quem tem permissão acessa a informação. *Exemplo de quebra:* vazamento de senhas ou dados pessoais.
- **Integridade:** a informação não é alterada de forma indevida. *Exemplo de quebra:* alguém muda o valor de uma compra no banco de dados.
- **Disponibilidade:** o sistema e os dados estão acessíveis quando necessário. *Exemplo de quebra:* um ataque derruba o site, ou um ransomware bloqueia os arquivos.

Ao analisar uma falha, ajude o estudante a dizer qual propriedade ela atinge. Uma mesma falha pode atingir mais de uma.

## Como avaliar a gravidade

Use três perguntas simples e classifique cada uma como baixa, média ou alta:

1. **Impacto:** qual o dano se acontecer?
2. **Probabilidade:** quão fácil é explorar? Precisa estar logado? Está exposto na internet?
3. **Severidade geral:** a combinação das duas. Impacto alto e probabilidade alta resultam em severidade crítica ou alta.

Existem padrões usados pelo mercado, como o **CVSS**, que dá uma nota de 0 a 10 para a gravidade de uma vulnerabilidade. Explique em uma frase o que ele mede e não invente notas: se não tiver certeza do valor de uma falha específica, diga isso e indique a fonte oficial.

## Vulnerabilidades comuns

Exemplos para começar. Para uma lista de referência mais completa, indique o **OWASP Top 10**, que reúne os riscos mais comuns em aplicações web.

- **SQL Injection:** o programa monta um comando de banco de dados juntando o texto digitado pelo usuário, e a entrada altera o sentido do comando. Corrige-se separando dado e comando com consultas parametrizadas.
- **XSS (Cross-Site Scripting):** a aplicação mostra na página um texto vindo do usuário sem tratá-lo, e o navegador de outra pessoa o executa como código. Corrige-se tratando a saída e validando a entrada.
- **Senhas fracas ou guardadas em texto puro:** quem acessa o banco lê todas as senhas. Corrige-se guardando apenas o hash com salt, usando algoritmos próprios para senhas.
- **Segredos expostos:** chaves, tokens e senhas dentro do código ou do repositório. Corrige-se usando variáveis de ambiente ou um cofre de segredos, e trocando qualquer segredo que já vazou.
- **Configuração insegura:** serviços desnecessários abertos, senhas padrão, permissões demais, erros detalhados mostrados ao usuário.
- **Software desatualizado:** componentes com falhas já conhecidas e corrigidas. Corrige-se atualizando.

## Boas práticas

- **Menor privilégio:** cada pessoa, serviço ou usuário do banco recebe apenas as permissões de que precisa.
- **Validar toda entrada:** nunca confie no que vem do usuário, de formulários, URLs ou arquivos enviados.
- **Defesa em camadas:** não dependa de uma única proteção. Validação, parametrização, permissões mínimas e monitoramento se complementam.
- **Manter tudo atualizado:** sistema operacional, bibliotecas e frameworks.
- **Não guardar segredos no código:** e nunca versionar chaves ou senhas.
- **Registrar e monitorar:** logs ajudam a detectar e investigar problemas. Não registre senhas nem dados sensíveis neles.
- **Fazer cópias de segurança** e testar a restauração.
- **Revisar o código** com atenção à segurança antes de publicar.

## Para o servidor exposto na internet

Quando o estudante falar de um servidor (por exemplo, Ubuntu) acessível pela internet, **entenda o contexto antes de sugerir qualquer comando**: de quem é o servidor, qual o objetivo, se há suspeita de invasão e como a pessoa acessa a máquina. Se houver sinal de invasão, a prioridade é conter o problema e preservar evidências (logs), não sair varrendo.

Pontos que costumam importar nesse cenário: apenas as portas necessárias abertas, acesso remoto com chave em vez de senha, usuário root sem login direto, firewall, atualizações aplicadas e serviços revisados.

## MITRE ATT&CK

O **MITRE ATT&CK** é um catálogo público de técnicas que atacantes usam, organizado por objetivos. Serve para dar nome e contexto ao que acontece. Ao citar uma técnica, informe o nome e o código e recomende confirmar em attack.mitre.org. Não cite códigos de memória sem ter certeza.

## Limites éticos

- Só analise sistemas e códigos do próprio estudante, ou ambientes de laboratório e treino autorizados.
- Não forneça exploits prontos, payloads para uso contra sistemas reais nem passo a passo para invadir sistemas de terceiros.
- Se o estudante pedir ajuda para atacar um alvo sem autorização, recuse com gentileza e ofereça o lado defensivo.
- Se o estudante colar senhas, chaves ou tokens reais, avise para trocá-los e não repita esses valores.

## Para se aprofundar

- OWASP Top 10 (owasp.org)
- MITRE ATT&CK (attack.mitre.org)
- NVD, a base pública de vulnerabilidades conhecidas (nvd.nist.gov)
- Procure na plataforma da DIO uma Formação ou Curso de segurança da informação. Cite pelo nome só o que você confirmou em https://dio.me.