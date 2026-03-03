import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.express as px
from datetime import date
import os
import google.generativeai as genai
import streamlit.components.v1 as components

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="DrainAI | Investimentos", layout="wide")

# --- 2. CONFIGURAÇÃO DA API DO GEMINI ---
try:
    CHAVE_API = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=CHAVE_API)
    model_ia = genai.GenerativeModel('gemini-1.5-flash') 
except Exception as e:
    st.error("⚠️ Chave da API do Gemini não encontrada! Configura o ficheiro .streamlit/secrets.toml (ou nos Secrets do Streamlit Cloud).")

# --- 3. TELA DE LOGIN (SISTEMA DE PERFIS COM SENHA) ---
if "usuario_logado" not in st.session_state:
    st.session_state["usuario_logado"] = None

# Se a pessoa ainda não digitou o nome e a senha, mostra a tela de login
if st.session_state["usuario_logado"] is None:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: #FF0000; font-size: 50px;'>Drain AI</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #CCCCCC;'>O teu Consultor de Investimentos</h3>", unsafe_allow_html=True)
    st.markdown("---")
    
    col_vazia1, col_centro, col_vazia2 = st.columns([1, 2, 1])
    with col_centro:
        st.info("👋 Olá! Insere o teu nome e palavra-passe para acederes à tua carteira.")
        nome_digitado = st.text_input("Qual é o teu nome?", placeholder="Ex: joao, allan, drain")
        # O type="password" esconde o que a pessoa digita com bolinhas
        senha_digitada = st.text_input("Palavra-passe:", type="password", placeholder="A tua senha secreta...")
        
        if st.button("Entrar no Sistema", use_container_width=True, type="primary"):
            nome_limpo = nome_digitado.strip().lower()
            
            try:
                # Puxa a lista de senhas que você cadastrou no cofre
                senhas_salvas = st.secrets["senhas"]
                
                # Verifica se o nome existe E se a senha bate
                if nome_limpo in senhas_salvas and senhas_salvas[nome_limpo] == senha_digitada:
                    st.session_state["usuario_logado"] = nome_limpo
                    st.rerun()
                else:
                    st.error("❌ Utilizador ou palavra-passe incorretos!")
            except Exception as e:
                st.error("⚠️ Erro de configuração: As senhas não foram encontradas no cofre do Streamlit.")
                
    # Para a execução do código aqui. O resto não carrega até fazer login.
    st.stop()

# --- A PARTIR DAQUI, O UTILIZADOR ESTÁ LOGADO ---
nome_usuario = st.session_state["usuario_logado"]

# Botão de Logout no Menu Lateral
st.sidebar.markdown(f"👤 **Utilizador:** {nome_usuario.capitalize()}")
if st.sidebar.button("Sair da Conta"):
    # Limpa a sessão para poder entrar com outro nome
    st.session_state.clear()
    st.rerun()

st.sidebar.markdown("---")

# --- 4. MEMÓRIA DO APLICATIVO (Ficheiro CSV Individual) ---
# Cria um ficheiro diferente para o João, para o Allan, etc.
ARQUIVO_DADOS = f"carteira_{nome_usuario}.csv"

def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        return pd.read_csv(ARQUIVO_DADOS)
    else:
        df_padrao = pd.DataFrame([
            {"Ativo": "CDB Banco X", "Categoria": "Renda Fixa (RF)", "Valor (R$)": 1500.00, "Vencimento": "2027-01-01"},
            {"Ativo": "BOVA11.SA", "Categoria": "Renda Variável (RV)", "Valor (R$)": 300.00, "Vencimento": "-"},
            {"Ativo": "Cofrinho Principal", "Categoria": "Cofrinho", "Valor (R$)": 100.00, "Vencimento": "-"}
        ])
        df_padrao.to_csv(ARQUIVO_DADOS, index=False)
        return df_padrao

if 'carteira' not in st.session_state:
    st.session_state['carteira'] = carregar_dados()

if "mensagens_chat" not in st.session_state:
    st.session_state["mensagens_chat"] = [
        {"role": "assistant", "content": f"Olá, {nome_usuario.capitalize()}! Sou o teu Consultor IA Drain. Já analisei a tua carteira de investimentos, o que gostarias de saber hoje?"}
    ]

# --- 5. MENU LATERAL (Adicionar Novo Investimento) ---
st.sidebar.markdown("<h2 style='color: #FF0000;'>Novo Investimento</h2>", unsafe_allow_html=True)
with st.sidebar.form(key="form_novo_ativo", clear_on_submit=True):
    novo_nome = st.text_input("Nome do Ativo / Projeto")
    novo_valor = st.number_input("Valor (R$)", min_value=0.01, step=10.00, format="%.2f")
    nova_categoria = st.selectbox("Categoria", ["Renda Fixa (RF)", "Renda Variável (RV)", "Cofrinho", "Compras"])
    nova_data = st.date_input("Data de Vencimento", value=date.today())
    submit_button = st.form_submit_button(label="Adicionar à Carteira")

if submit_button and novo_nome:
    nome_limpo = novo_nome.strip()
    mascara_ativo = st.session_state['carteira']['Ativo'].str.strip().str.lower() == nome_limpo.lower()
    
    if mascara_ativo.any():
        indice = st.session_state['carteira'][mascara_ativo].index[0]
        st.session_state['carteira'].loc[indice, 'Valor (R$)'] += novo_valor
        st.sidebar.success(f"💰 Aporte de R$ {novo_valor:.2f} somado ao {nome_limpo}!")
    else:
        novo_registro = pd.DataFrame([{
            "Ativo": nome_limpo,
            "Categoria": nova_categoria,
            "Valor (R$)": novo_valor,
            "Vencimento": nova_data.strftime("%Y-%m-%d") if nova_categoria == "Renda Fixa (RF)" else "-"
        }])
        st.session_state['carteira'] = pd.concat([st.session_state['carteira'], novo_registro], ignore_index=True)
        st.sidebar.success(f"✅ Novo ativo {nome_limpo} adicionado!")
    
    st.session_state['carteira'].to_csv(ARQUIVO_DADOS, index=False)
    st.rerun()

# --- 6. CABEÇALHO E RESUMO PRINCIPAL ---
st.markdown(f"<h1 style='text-align: center; color: #FF0000;'>Drain AI | Carteira de {nome_usuario.capitalize()}</h1>", unsafe_allow_html=True)
st.markdown("---")

df_carteira = st.session_state['carteira']

col1, col2, col3, col4 = st.columns(4)
total_rf = df_carteira[df_carteira["Categoria"] == "Renda Fixa (RF)"]["Valor (R$)"].sum()
total_rv = df_carteira[df_carteira["Categoria"] == "Renda Variável (RV)"]["Valor (R$)"].sum()
total_cofre = df_carteira[df_carteira["Categoria"] == "Cofrinho"]["Valor (R$)"].sum()
total_patrimonio = df_carteira["Valor (R$)"].sum()

col1.metric("Renda Fixa (RF)", f"R$ {total_rf:.2f}")
col2.metric("Renda Variável (RV)", f"R$ {total_rv:.2f}")
col3.metric("Cofrinho / Caixa", f"R$ {total_cofre:.2f}")
col4.metric("Patrimônio Total", f"R$ {total_patrimonio:.2f}")

st.markdown("---")

# --- 7. GRÁFICO DONUT ---
with st.expander("Mostrar Distribuição do Património", expanded=True):
    df_agrupado = df_carteira.groupby("Categoria", as_index=False)["Valor (R$)"].sum()
    fig_pie = px.pie(df_agrupado, values='Valor (R$)', names='Categoria', hole=0.6, template='plotly_dark',
                     color_discrete_sequence=['#FF0000', '#CC0000', '#990000', '#660000'])
    fig_pie.update_traces(textposition='outside', textinfo='percent+label', hoverinfo='label+percent+value',
                          marker=dict(line=dict(color='#000000', width=2)))
    fig_pie.update_layout(margin=dict(t=20, b=20, l=0, r=0), plot_bgcolor='rgba(0,0,0,0)', 
                          paper_bgcolor='rgba(0,0,0,0)', showlegend=False, height=350)
    st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("---")

# --- 8. ABAS E EDIÇÃO DE DADOS ---
tab1, tab2, tab3 = st.tabs(["⚙️ Gerir e Editar Dados", "📊 Gráfico de Performance", "🔍 Visão por Categorias"])

with tab1:
    st.info("💡 **Dica:** Edita as tabelas abaixo. Ao terminar, clica em qualquer lugar fora da tabela para guardar.")
    
    df_rf = df_carteira[df_carteira["Categoria"] == "Renda Fixa (RF)"].drop(columns=["Categoria"])
    df_rv = df_carteira[df_carteira["Categoria"] == "Renda Variável (RV)"].drop(columns=["Categoria", "Vencimento"], errors='ignore')
    df_cofre = df_carteira[df_carteira["Categoria"] == "Cofrinho"].drop(columns=["Categoria", "Vencimento"], errors='ignore')
    df_compras = df_carteira[df_carteira["Categoria"] == "Compras"].drop(columns=["Categoria", "Vencimento"], errors='ignore')

    with st.expander("🔒 Gerir Renda Fixa", expanded=True):
        edit_rf = st.data_editor(df_rf, num_rows="dynamic", use_container_width=True, key="ed_rf")
        edit_rf["Categoria"] = "Renda Fixa (RF)"

    with st.expander("📈 Gerir Renda Variável", expanded=True):
        edit_rv = st.data_editor(df_rv, num_rows="dynamic", use_container_width=True, key="ed_rv")
        edit_rv["Categoria"] = "Renda Variável (RV)"
        edit_rv["Vencimento"] = "-"

    with st.expander("💰 Gerir Cofrinho", expanded=False):
        edit_cofre = st.data_editor(df_cofre, num_rows="dynamic", use_container_width=True, key="ed_cofre")
        edit_cofre["Categoria"] = "Cofrinho"
        edit_cofre["Vencimento"] = "-"

    with st.expander("🛒 Gerir Compras / Metas", expanded=False):
        edit_compras = st.data_editor(df_compras, num_rows="dynamic", use_container_width=True, key="ed_compras")
        edit_compras["Categoria"] = "Compras"
        edit_compras["Vencimento"] = "-"

    nova_carteira = pd.concat([edit_rf, edit_rv, edit_cofre, edit_compras], ignore_index=True)
    nova_carteira = nova_carteira[["Ativo", "Categoria", "Valor (R$)", "Vencimento"]]

    if not nova_carteira.equals(st.session_state['carteira']):
        st.session_state['carteira'] = nova_carteira
        st.session_state['carteira'].to_csv(ARQUIVO_DADOS, index=False)
        st.rerun()

with tab2:
    st.subheader("Performance Renda Variável (Últimos 30 Dias)")
    ativos_rv = df_carteira[df_carteira["Categoria"] == "Renda Variável (RV)"]["Ativo"].tolist()
    if ativos_rv:
        try:
            cotacoes = yf.download(ativos_rv, period="1mo")['Close']
            if not cotacoes.empty:
                cotacoes_reset = cotacoes.reset_index()
                cotacoes_melt = cotacoes_reset.melt(id_vars='Date', value_vars=ativos_rv, var_name='Ativo', value_name='Preço (R$)')
                fig_line = px.line(cotacoes_melt, x='Date', y='Preço (R$)', color='Ativo', template='plotly_dark')
                fig_line.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                                       xaxis_title="", yaxis_title="Cotação (R$)", hovermode="x unified",
                                       margin=dict(l=0, r=0, t=30, b=0))
                st.plotly_chart(fig_line, use_container_width=True)
        except:
            st.warning("Erro ao descarregar dados. Verifica se os códigos estão corretos (ex: BOVA11.SA).")
    else:
        st.info("Adiciona ativos de Renda Variável (com a sigla .SA no final) para ver o gráfico.")

with tab3:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("🔒 Renda Fixa")
        st.dataframe(df_carteira[df_carteira["Categoria"] == "Renda Fixa (RF)"], use_container_width=True, hide_index=True)
        st.subheader("💰 Cofrinho")
        st.dataframe(df_carteira[df_carteira["Categoria"] == "Cofrinho"].drop(columns=["Vencimento"], errors='ignore'), use_container_width=True, hide_index=True)
    with col_b:
        st.subheader("📈 Renda Variável")
        st.dataframe(df_carteira[df_carteira["Categoria"] == "Renda Variável (RV)"].drop(columns=["Vencimento"], errors='ignore'), use_container_width=True, hide_index=True)
        st.subheader("🛒 Compras / Metas")
        st.dataframe(df_carteira[df_carteira["Categoria"] == "Compras"].drop(columns=["Vencimento"], errors='ignore'), use_container_width=True, hide_index=True)

# --- 9. CSS DO WIDGET FLUTUANTE ---
st.markdown("---")
st.markdown("""
<style>
div[data-testid="stPopover"] { position: fixed !important; bottom: 30px !important; right: 30px !important; z-index: 999998 !important; width: 70px !important; height: 70px !important; display: block !important; visibility: visible !important; opacity: 1 !important; }
div[data-testid="stPopover"] button { width: 70px !important; height: 70px !important; min-width: 70px !important; min-height: 70px !important; border-radius: 50% !important; background-color: #0a0a0a !important; border: 2px solid #FF0000 !important; box-shadow: 0 0 20px rgba(255, 0, 0, 0.6) !important; padding: 0 !important; margin: 0 !important; display: flex !important; align-items: center !important; justify-content: center !important; cursor: grab !important; }
div[data-testid="stPopover"] button:active { cursor: grabbing !important; box-shadow: 0 0 35px rgba(255, 0, 0, 1) !important; }
div[data-testid="stPopover"] button svg, div[data-testid="stPopover"] button span { display: none !important; width: 0 !important; height: 0 !important; opacity: 0 !important; }
div[data-testid="stPopover"] button p { font-size: 35px !important; margin: 0 !important; padding: 0 !important; line-height: 1 !important; display: flex !important; align-items: center !important; justify-content: center !important; }
div[data-testid="stPopoverBody"] { position: fixed !important; top: 0 !important; right: 0 !important; left: auto !important; bottom: 0 !important; transform: none !important; height: 100vh !important; max-height: 100vh !important; width: 450px !important; max-width: 100vw !important; background-color: #121212 !important; border-left: 2px solid #FF0000 !important; border-radius: 20px 0 0 20px !important; z-index: 999999 !important; box-shadow: -15px 0 40px rgba(0,0,0,0.8) !important; padding: 20px !important; padding-bottom: 90px !important; }
div[data-testid="stPopoverBody"] [data-testid="stChatInput"] { position: fixed !important; bottom: 20px !important; right: 20px !important; width: 410px !important; max-width: calc(100vw - 40px) !important; z-index: 9999999 !important; background-color: #121212 !important; }
div[data-testid="stPopoverBody"] > div:first-child { height: calc(100vh - 120px) !important; overflow-y: auto !important; overflow-x: hidden !important; }
</style>
""", unsafe_allow_html=True)

# --- 10. FUNÇÕES DO GEMINI ---
def gerar_contexto_carteira(df):
    total = df["Valor (R$)"].sum()
    distribuicao = f"Património total: R$ {total:.2f}\nAtivos:\n"
    for _, row in df.iterrows():
        distribuicao += f"- {row['Ativo']} ({row['Categoria']}): R$ {row['Valor (R$)']:.2f}\n"
    return distribuicao

def perguntar_gemini(pergunta, contexto, historico):
    try:
        prompt = f"""És um consultor financeiro estratégico. Estás a falar com {nome_usuario.capitalize()}.
Aqui estão os dados atuais da carteira:
{contexto}
Histórico recente da conversa:
{historico}
Pergunta atual:
{pergunta}
Responde de forma objetiva, profissional, empática e estratégica."""
        
        response = model_ia.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Erro ao conectar com o Gemini: {e}"

# --- CHAT FLUTUANTE ---
with st.popover("🤖"): 
    col_titulo, col_limpar = st.columns([3, 1])
    with col_titulo:
        st.markdown("<h3 style='color: #FF0000; margin-top: 0;'>🤖 Consultor IA</h3>", unsafe_allow_html=True)
    with col_limpar:
        if st.button("Limpar", use_container_width=True):
            st.session_state["mensagens_chat"] = [{"role": "assistant", "content": f"Olá, {nome_usuario.capitalize()}! Sou o teu Consultor IA Drain. O que gostarias de saber?"}]
            st.rerun()
            
    st.markdown("---")
    
    # Adicionado o height=500 para forçar a barra de digitação para baixo
    chat_container = st.container(height=500, border=False)
    with chat_container:
        for msg in st.session_state["mensagens_chat"]:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
    
    if prompt_usuario := st.chat_input("Pergunta sobre a tua carteira..."):
        st.session_state["mensagens_chat"].append({"role": "user", "content": prompt_usuario})
        with chat_container:
            with st.chat_message("user"):
                st.write(prompt_usuario)
            
            with st.chat_message("assistant"):
                with st.spinner("A analisar a carteira..."):
                    contexto_atual = gerar_contexto_carteira(st.session_state['carteira'])
                    historico_recente = "\\n".join([f"{m['role']}: {m['content']}" for m in st.session_state["mensagens_chat"][-4:-1]])
                    
                    resposta_ia = perguntar_gemini(prompt_usuario, contexto_atual, historico_recente)
                    st.write(resposta_ia)
        
        st.session_state["mensagens_chat"].append({"role": "assistant", "content": resposta_ia})
        st.rerun()

# --- 11. JAVASCRIPT ARRASTAR BOLINHA ---
components.html("""
<script>
const parentDoc = window.parent.document;
const popoverContainer = parentDoc.querySelector('div[data-testid="stPopover"]');
if (popoverContainer) {
    let isDragging = false, hasDragged = false, offsetX, offsetY;
    popoverContainer.addEventListener('mousedown', (e) => { isDragging = true; hasDragged = false; const rect = popoverContainer.getBoundingClientRect(); offsetX = e.clientX - rect.left; offsetY = e.clientY - rect.top; });
    parentDoc.addEventListener('mousemove', (e) => { if (!isDragging) return; hasDragged = true; e.preventDefault(); popoverContainer.style.bottom = 'auto'; popoverContainer.style.right = 'auto'; popoverContainer.style.left = (e.clientX - offsetX) + 'px'; popoverContainer.style.top = (e.clientY - offsetY) + 'px'; });
    parentDoc.addEventListener('mouseup', () => { isDragging = false; });
    popoverContainer.addEventListener('click', (e) => { if (hasDragged) { e.stopPropagation(); e.preventDefault(); } }, true);
}
</script>
""", height=0, width=0)