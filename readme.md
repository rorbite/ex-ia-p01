# objetivos

Montar um sistema que:
- permite cadastrar temas
- para cada tema monitorar as noticias
- gerar resumos das notícias
- os canais de monitoramento podem evoluir, ou seja, serem cadastrados novos ao longo do tempo
- os canais iniciais devem ser google, facebook e twitter

A arquitetura do sistema para evolução local:
- ter separação backend e frontend
- backend em python usando fastapi
- frontend em react, com next.js, usando ambientação do site moderna
- preferencia para uso de docker com colima, kind e tilt

Sobre o processo de desenvolvimento, o agente de IA deve:
- considerar que todas as construções devem ser feitas a partir deste diretório como raiz
- considerar a geração da estrutura de diretórios necessária, incluindo diretório para armazenar a memória do desenvolvimento como arquivos texto indicando as etapas, decisões tomadas e demais informações relevantes para a evolução adequada do projeto
- usar git para gerar as experimentações em branchs
- usar docker local para executar e testar as construções, iterando sobre os resultados e gerando correções até estabilizar
- usar comandos shell script para operar o docker da forma necessária
- sugerir a construção inicial dos diretórios, a instalação dos frameworks necessários, a criação dos dockerfiles
- separar pedidos complexos em tarefas pequenas, executáveis e testáveis. planos grandes devem ser divididos em pequenas tarefas adequadas a pequenos passos de evolução da solução
- considerar gerar testes adequados, tanto unitários quanto integrados
- considerar o uso de ferramentas como cypress, executando localmente também em docker
- considerar que podem haver iterações de levantamento de perguntas, com necessidade de respostas pelo host (eu), para refinar planos para próximas iterações

