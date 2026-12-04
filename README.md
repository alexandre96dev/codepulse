# CodePulse

Agente conversacional do CrewAI para gerar e editar código. Pedidos de implementação salvam os arquivos automaticamente na raiz da pasta em que o agente foi iniciado.

## Executar

Para usar o Ollama local, configure o modelo instalado e o endereço do serviço no `.env`.

```dotenv
MODEL=ollama/llama3:latest
OLLAMA_BASE_URL=http://localhost:11434
```

Para usar a OpenAI diretamente, configure `OPENAI_API_KEY` conforme `.env.example`. O modelo padrão é `openai/gpt-6-luna`.

Execute na raiz do projeto.

```sh
crewai install
crewai run
```

No chat, experimente “Faça o código em Python do jogo da cobrinha” ou “Crie um programa em JavaScript que formate uma data”. Você pode indicar o nome do arquivo. O agente escolhe um nome quando ele fica a seu critério.

`inspect_workspace` consulta arquivos e diretórios do projeto. `write_code_file` cria arquivos de texto na raiz e só sobrescreve um arquivo quando o agente solicita uma edição explícita. As skills `generate-code` e `edit-code` orientam esses fluxos. Revisões e explicações ficam no chat. Execute e teste o código gerado com as ferramentas da linguagem.
