Markdown
# 📊 DrainAI | Dashboard de Investimentos & Consultor IA (Gemini)

O **DrainAI** é um Dashboard interativo de gestão de portfólio de investimentos construído com Python e Streamlit. Ele permite gerenciar seus ativos de forma visual e conta com um **Consultor Financeiro de IA Flutuante**, alimentado pelo Google Gemini, capaz de analisar sua carteira e tirar dúvidas estratégicas em tempo real.

---

## ✨ Funcionalidades Principais

* **Gestão de Carteira:** Adicione, edite e acompanhe seus ativos (Renda Fixa, Renda Variável, Cofrinho e Metas de Compras). Os dados são salvos automaticamente no arquivo local `carteira_drainai.csv`.
* **Gráficos Interativos:** Visualização da distribuição do patrimônio em um gráfico Donut (Plotly) e performance de Renda Variável nos últimos 30 dias com dados ao vivo (via Yahoo Finance).
* **Consultor IA Flutuante:** Um widget de chat arrastável e responsivo, integrado à API do Google Gemini, que mantém o contexto da sua carteira para respostas personalizadas.

---

## 🛠️ Pré-requisitos

Antes de começar, você precisará ter:
1. [Python 3.9 ou superior](https://www.python.org/downloads/) instalado no seu computador.
2. Uma chave de API gratuita do Google Gemini. ([Você pode gerar a sua gratuitamente no Google AI Studio](https://aistudio.google.com/)).

---

## 🚀 Como Instalar e Configurar

Siga os passos abaixo exatamente nesta ordem para preparar o ambiente na sua máquina.

### 1. Preparando o arquivo de Requisitos
O Python precisa saber quais bibliotecas baixar. Na mesma pasta onde está o seu arquivo de código (`app.py`), crie um arquivo de texto chamado **`requirements.txt`** e cole o seguinte conteúdo dentro dele:

```text
streamlit
pandas
yfinance
plotly
google-generativeai
2. Instalando as Bibliotecas
Abra o seu Terminal (Prompt de Comando ou PowerShell), navegue até a pasta do projeto e execute o comando abaixo. Esse comando vai ler o arquivo que você acabou de criar e instalar tudo automaticamente:

Bash
pip install -r requirements.txt
3. Configurando a Chave da IA (API Key)
O sistema precisa da sua chave do Google Gemini para a IA funcionar com segurança, sem expor sua senha no código.

Dentro da pasta principal do projeto, crie uma nova pasta chamada exatamente .streamlit (não esqueça do ponto inicial).

Dentro da pasta .streamlit, crie um arquivo de texto chamado secrets.toml.

Abra o secrets.toml no Bloco de Notas e adicione a sua chave no formato abaixo:

Ini, TOML
GEMINI_API_KEY = "COLE_SUA_CHAVE_GIGANTE_AQUI_DENTRO_DAS_ASPAS"
▶️ Como Rodar o Sistema
Sempre que quiser usar o DrainAI na sua máquina, o processo é muito simples.

Abra o Terminal e vá até a pasta do projeto.

Digite o seguinte comando e aperte Enter:

Bash
streamlit run app.py
O sistema irá iniciar o servidor local e abrirá automaticamente no seu navegador padrão (geralmente no endereço http://localhost:8501).

🌐 Como Fazer o Deploy (Compartilhar o Link)
Se você quiser colocar o DrainAI na internet para acessar pelo celular ou compartilhar com amigos:

Crie uma conta no GitHub e crie um repositório público.

Faça o upload de apenas dois arquivos para lá: app.py e requirements.txt.

🚨 MUITO IMPORTANTE: NUNCA faça upload da pasta .streamlit ou do arquivo secrets.toml. A sua chave deve ser mantida em segredo.

Acesse o Streamlit Community Cloud e faça login com seu GitHub.

Clique em "New app" e selecione o repositório que você acabou de criar.

Antes de clicar em Deploy, vá em "Advanced settings..." (Configurações avançadas). Vai abrir uma caixa chamada "Secrets". Cole sua chave lá da mesma forma que fez no arquivo local (GEMINI_API_KEY = "sua_chave").

Salve e clique em Deploy! Em poucos minutos, seu aplicativo estará no ar com um link público pronto para ser compartilhado!
