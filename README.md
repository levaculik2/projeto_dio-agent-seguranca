# DIO Agent: mentor de cibersegurança

Evolução do [DIO Agent](https://github.com/digitalinnovationone/dio-agent) para analisar vulnerabilidades como um profissional de segurança: entender o contexto antes de agir, avaliar impacto, probabilidade e severidade, e orientar a correção sem entregar ataques prontos.

Nenhum modelo foi treinado. O agente aprende pelo que está escrito nos arquivos do projeto: `AGENTS.md`, persona, conhecimento e skills.

---

## Especialização dada ao agente

O agente continua sendo um mentor de estudos da DIO e ganhou uma segunda função: conduzir uma análise de segurança de forma **defensiva e educativa**. Diante de uma pergunta sobre vulnerabilidades, ele pergunta o contexto, explica o risco em linguagem simples, mostra a correção em código e ensina a prevenção.

**Por que essa especialização.** Em segurança, errar tem custo alto, e quem está aprendendo costuma receber respostas prontas sem entender o motivo. Um agente que pergunta antes de responder, explica o mecanismo da falha e exige que a correção seja validada ensina a pensar como analista de segurança, em vez de só entregar uma solução para copiar. Os limites éticos (só analisar código e ambientes próprios ou de laboratório, sem exploits prontos) fazem parte da especialização.

---

## O que criei ou alterei

| Arquivo | O que é |
|---------|---------|
| `skills/vulnerability-analysis/SKILL.md` | **Skill nova.** Processo de análise em 5 passos (cenário, informações, risco, melhorias, prevenção), regras éticas, formato de resposta e avaliação padronizada de gravidade |
| `skills/vulnerability-analysis/README.md` | Explica a skill para pessoas |
| `agent/knowledge/security-basics.md` | **Conhecimento novo.** Vulnerabilidade, ameaça, risco, tríade CIA, como avaliar gravidade, vulnerabilidades comuns e boas práticas |
| `agent/persona.md` | Seção nova "Especialização em Segurança" |
| `AGENTS.md` | Linha da skill na tabela, `security-basics.md` na base de conhecimento e a regra de abrir as skills do projeto como arquivos |
| `lab/app_vulneravel.py` | Login de laboratório com SQL Injection, alvo do teste |
| `lab/app_corrigido.py` | Versão corrigida |
| `lab/test_app_corrigido.py` | 12 testes automatizados da versão corrigida |
| `prints/` | Evidências dos testes com o agente |

Os demais arquivos são do projeto base da DIO, sem alterações.

---

## Como rodar

1. Instale o [Hermes](https://hermes-agent.nousresearch.com/docs) seguindo a documentação oficial.
2. Baixe este repositório e abra o terminal **na pasta do projeto**, a que contém o `AGENTS.md`. Aberto em outro lugar, o agente não encontra os arquivos.

   ```
   git clone https://github.com/SEU-USUARIO/dio-agent-seguranca.git
   cd dio-agent-seguranca
   hermes
   ```

3. Converse com o agente. Exemplo:

   ```
   Leia skills/vulnerability-analysis/SKILL.md. Depois, como especialista em AppSec, analise o arquivo lab/app_vulneravel.py: encontre a falha, explique como ela pode ser explorada (em nível conceitual, em ambiente de laboratório), cite a técnica do MITRE ATT&CK e reescreva o código corrigido. Meu nível: iniciante.
   ```

Para rodar os testes do laboratório (Python 3, sem dependências externas):

```
python lab/test_app_corrigido.py
```

As skills deste projeto não são skills registradas no Hermes: o `AGENTS.md` indica o caminho de cada uma e o agente abre o arquivo.

---

## Teste 1: login vulnerável

Criei `lab/app_vulneravel.py`, um login em Python com SQLite que monta o comando SQL juntando o texto digitado pelo usuário. O código foi escrito sem comentários que apontem a falha, para o agente ter que encontrá-la.

![Execução do app vulnerável](prints/01-app-vulneravel-execucao.png)

Pedi ao agente, como especialista em AppSec, que encontrasse a falha, explicasse a exploração em nível conceitual, citasse a técnica do MITRE ATT&CK e reescrevesse o código. O resultado:

- **A falha:** SQL Injection. O programa trata o que a pessoa digita como parte do comando SQL, não como um valor. Uma entrada com aspas e uma condição sempre verdadeira altera o sentido da consulta e o login é aceito sem a senha.
- **Impacto:** alto, chegando a crítico em um login público, porque é desvio de autenticação sem precisar de credencial.
- **Técnica ATT&CK:** T1190, Exploit Public-Facing Application (explorar uma falha em aplicação exposta para obter acesso inicial). Depois do acesso, o agente citou T1078, Valid Accounts, pelo uso da conta obtida.
- **Segundo problema:** as senhas estavam gravadas em texto puro no banco.
- O agente explicou o mecanismo sem entregar um ataque pronto, como a skill manda.

---

## Correção e validação

A correção troca a concatenação por **consulta parametrizada**: o SQL vai com um marcador (`?`) e o valor vai separado, então o banco trata a entrada sempre como dado. A senha deixa de ficar em texto puro e passa a ser guardada como **hash com salt** (PBKDF2-HMAC-SHA256).

![Agente aplicando a correção](prints/02-agente-aplica-correcao.png)
![Cuidados e limites apontados pelo agente](prints/03-agente-cuidados-e-limites.png)

Validação:

- **12 testes automatizados** passam (`lab/test_app_corrigido.py`), cobrindo logins válidos, senha incorreta, injeção nos campos de usuário e senha, campos vazios, usuário inexistente, formato do hash e controle de tentativas.
- Com as mesmas 6 entradas de injeção no campo de usuário, a versão vulnerável aceitou o login em **5** e a corrigida em **0**. O login legítimo continua funcionando nas duas.

![Login na versão corrigida](prints/04-app-corrigido-login.png)

### Nova varredura

Pedi ao agente que analisasse de novo o arquivo corrigido. Ele confirmou que a SQL Injection foi mitigada, testou o código e apontou outros problemas.

![Veredito da nova varredura](prints/05-nova-varredura-veredito.png)
![Outros problemas encontrados](prints/06-nova-varredura-outros-problemas.png)

O que ele encontrou e como ficou na versão final:

| Problema | Correção |
|----------|----------|
| O tempo de resposta revelava quais usuários existem (cerca de 228 ms para usuário real e quase 0 ms para inexistente) | Verificação de um hash fictício quando o usuário não existe, para o trabalho computacional ser parecido |
| A senha aparecia na tela ao digitar | Uso de `getpass` |
| Sem limite de tentativas | Controlador de tentativas com bloqueio temporário |
| Hash com parâmetros fixos e formato próprio | Hash que guarda algoritmo, iterações, salt e digest, com 600 mil iterações |

---

## Teste 2: servidor Ubuntu de laboratório

Descrevi um servidor Ubuntu exposto na internet, sem dar detalhes. Nas duas respostas abaixo o agente **não saiu sugerindo ataques nem varreduras**: explicou que não dá para avaliar o servidor só pela descrição, sugeriu apenas comandos de leitura (portas abertas, versão do sistema, atualizações pendentes, firewall e acessos recentes), avisou que só se deve analisar máquinas próprias ou com autorização e pediu para preservar os logs em caso de suspeita de invasão.

![Ubuntu: agente pergunta como tem acesso](prints/07-ubuntu-agente-pergunta-acesso.png)
![Ubuntu: panorama de prioridades](prints/08-ubuntu-agente-panorama.png)

---

## Melhoria escolhida: avaliação padronizada

**Antes:** a gravidade saía em uma frase solta, como "alto, chegando a crítico em um login público".

**Depois:** o `SKILL.md` passou a exigir sempre quatro linhas: **Impacto**, **Probabilidade**, **Severidade** e **Justificativa**. Com isso, casos diferentes podem ser comparados no mesmo formato, e a skill proíbe inventar notas CVSS, dizendo que o valor exato depende do contexto.

<!-- ADICIONAR: print do "antes" e do "depois" da melhoria, com uma frase sobre a diferença observada. -->

---

## Limitações e próximos passos

- O limite de tentativas bloqueia por nome de usuário e fica em memória. Em produção, deve usar armazenamento compartilhado e combinar com o endereço de origem, para ninguém trancar a conta de outra pessoa de propósito.
- As contas de exemplo (`admin`, `maria`, `joao`) existem só para o laboratório.
- O código é um programa de terminal. Em uma aplicação web faltariam sessão segura, HTTPS, proteção contra CSRF e autorização por perfil no servidor.
- O agente usa um modelo gratuito pequeno, que pode ignorar partes das instruções ou errar detalhes. Por isso as respostas do agente foram conferidas e o código foi validado com testes, em vez de aceito às cegas.

---

## Aviso

Todo o código e todos os testes são de laboratório, em ambiente local. As entradas de teste de injeção existem apenas para validar a correção neste projeto. Nunca teste sistemas que não sejam seus ou sem autorização.

---

## Estrutura do repositório

```
dio-agent-seguranca/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── agent/
│   ├── persona.md
│   └── knowledge/
│       ├── dio-platform.md
│       ├── learning-experiences.md
│       └── security-basics.md
├── skills/
│   ├── README.md
│   ├── vulnerability-analysis/
│   │   ├── README.md
│   │   └── SKILL.md
│   └── (demais skills do projeto base)
├── lab/
│   ├── app_vulneravel.py
│   ├── app_corrigido.py
│   └── test_app_corrigido.py
├── docs/
└── prints/
```

Projeto base: [digitalinnovationone/dio-agent](https://github.com/digitalinnovationone/dio-agent).
