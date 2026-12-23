import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(page_title="ATM Defense Simulator", layout="wide")

st.title("🛡️ Simulatore Avanzato di Difesa ATM contro Attacchi "Marmotta"")
st.markdown("Questo simulatore permette di configurare i parametri strutturali ed elettronici di un bancomat per valutare l'efficacia dei sistemi di difesa nel contenere un'esplosione da saturazione di gas.")

# --- Funzioni di Calcolo e Grafica ---
def disegna_grafico_costi(spessore, valvole, sensore, tempo_reazione, ibns, nebbiogeno, inerte):
    componenti = []
    costi_min = []
    costi_max = []

    # Blindatura
    fattore_acciaio = (spessore - 10) / 50.0
    componenti.append("Blindatura Acciaio")
    costi_min.append(3500 + (fattore_acciaio * 2500))
    costi_max.append(6000 + (fattore_acciaio * 2000))

    if valvole:
        componenti.append("Valvole Sfogo")
        costi_min.append(1200)
        costi_max.append(2000)

    if sensore:
        componenti.append("Sensore Gas")
        costi_min.append(450)
        costi_max.append(800)

    if sensore and tempo_reazione <= 2.0:
        complessita_sw = 1.5 if tempo_reazione <= 1.0 else 1.0
        componenti.append("Software Reazione")
        costi_min.append(800 * complessita_sw)
        costi_max.append(1500 * complessita_sw)

    if ibns:
        componenti.append("Sistema IBNS")
        costi_min.append(2500)
        costi_max.append(4500)

    if nebbiogeno:
        componenti.append("Sistema Nebbiogeno")
        costi_min.append(1500)
        costi_max.append(2800)

    if inerte:
        componenti.append("Saturazione Inerte")
        costi_min.append(1800)
        costi_max.append(3200)

    componenti.append("Manodopera/Collaudo")
    costi_min.append(1000)
    costi_max.append(1800)

    costi_medi = [(mn + mx) / 2 for mn, mx in zip(costi_min, costi_max)]
    totale_medio = sum(costi_medi)

    fig, ax = plt.subplots(figsize=(10, 4))
    barre = ax.barh(componenti, costi_medi, color='skyblue', edgecolor='navy', alpha=0.8)

    for barra in barre:
        width = barra.get_width()
        ax.text(width + 100, barra.get_y() + barra.get_height()/2, f'€ {width:,.0f}',
                 va='center', ha='left', fontsize=10, fontweight='bold', color='navy')

    ax.set_title(f'Ripartizione Costi Medi (Totale Stimato: € {totale_medio:,.2f})', fontsize=12, fontweight='bold')
    ax.set_xlabel('Costo Stimato (€)')
    ax.grid(axis='x', linestyle='--', alpha=0.5)
    ax.set_xlim(0, max(costi_max) + 1500)
    plt.tight_layout()
    return fig

def disegna_grafico_prestazioni(spessore, valvole, sensore, tempo_reazione, nebbiogeno, inerte, tipo_gas, gas):
    spessori_test = np.linspace(10, 60, 100)
    soglie_rottura = spessori_test * 2.5

    moltiplicatori_gas = {
        'GPL / Butano': 10.0,
        'Propano': 13.0,
        'Acetilene (Altamente Detonante)': 18.0
    }
    moltiplicatore = moltiplicatori_gas.get(tipo_gas, 12.0)

    if sensore:
        if tempo_reazione <= 2.0:
            gas_efficace = max(0.0, gas - 8.0)
        else:
            gas_efficace = max(0.0, gas - 2.0)
        if nebbiogeno:
            gas_efficace *= 0.75
        if inerte and tempo_reazione <= 2.0:
            gas_efficace *= 0.40
    else:
        gas_efficace = gas

    fattore_sfogo = 0.4 if valvole else 1.0
    pressione_corrente = (gas_efficace * moltiplicatore) * fattore_sfogo

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(spessori_test, soglie_rottura, label='Soglia di Resistenza Strutturale (bar)', color='blue', linewidth=2)
    ax.fill_between(spessori_test, 0, soglie_rottura, facecolor='green', alpha=0.1, label='Zona Sicura (Struttura Integra)')
    ax.fill_between(spessori_test, soglie_rottura, max(soglie_rottura.max(), pressione_corrente) + 10, facecolor='red', alpha=0.1, label='Zona Pericolo')

    ax.scatter(spessore, pressione_corrente, color='black', s=100, zorder=5, label='Configurazione Corrente')
    ax.annotate(f'Punto di Lavoro ({pressione_corrente:.1f} bar)',
                 xy=(spessore, pressione_corrente),
                 xytext=(spessore + 2, pressione_corrente + 5),
                 arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=6))

    ax.set_title('Resistenza del Bancomat all'Esplosione')
    ax.set_xlabel('Spessore Blindatura Acciaio (mm)')
    ax.set_ylabel('Pressione Interna (bar)')
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='upper left')
    ax.set_xlim(10, 60)
    ax.set_ylim(0, max(soglie_rottura.max(), pressione_corrente) + 15)
    plt.tight_layout()
    return fig

# --- Layout Sidebar (Input) ---
st.sidebar.header("⚙️ Parametri Fisici e Struttura")
spessore_val = st.sidebar.slider("Spessore Acciaio blindatura (mm)", 10, 60, 25, 5)
sfoghi_val = st.sidebar.checkbox("Valvole di sfogo pressione attive", value=True)
ancoraggio_val = st.sidebar.checkbox("Ancoraggio a pavimento antisradicamento", value=True)
u_strutturale = st.sidebar.slider("Usura Strutturale ATM (%)", 0, 50, 10, 5)

st.sidebar.header("🛡️ Elettronica e Difese Attive")
sensore_val = st.sidebar.checkbox("Sensore rilevamento Gas", value=True)
tempo_val = st.sidebar.slider("Tempo reazione SW (secondi)", 0.5, 5.0, 1.5, 0.1)
ibns_val = st.sidebar.checkbox("Sistema macchiatura inchiostro IBNS", value=True)
nebbiogeno_val = st.sidebar.checkbox("Sistema nebbiogeno locale", value=False)
saturazione_val = st.sidebar.checkbox("Saturazione Gas Inerte (CO2/Azoto)", value=True)

st.sidebar.header("🔥 Scenario d'Attacco")
tipo_gas_val = st.sidebar.selectbox("Tipo di Gas Esplosivo", ['GPL / Butano', 'Propano', 'Acetilene (Altamente Detonante)'], index=1)
gas_qty_val = st.sidebar.slider("Quantità di Gas (litri)", 2.0, 20.0, 10.0, 1.0)
umidita_val = st.sidebar.slider("Umidità Interna ATM (% RH)", 10, 90, 45, 5)

# --- Calcoli di Simulazione ---
moltiplicatori_gas = {'GPL / Butano': 10.0, 'Propano': 13.0, 'Acetilene (Altamente Detonante)': 18.0}
moltiplicatore = moltiplicatori_gas[tipo_gas_val] * (1.0 - (umidita_val / 200.0))

rilevato = False
gas_neutralizzato = False

if sensore_val:
    rilevato = True
    if tempo_val <= 2.0:
        gas_neutralizzato = True
        gas_efficace = max(0.0, gas_qty_val - 8.0)
    else:
        gas_efficace = max(0.0, gas_qty_val - 2.0)
    if nebbiogeno_val:
        gas_efficace *= 0.75
    if saturazione_val and gas_neutralizzato:
        gas_efficace *= 0.40
else:
    gas_efficace = gas_qty_val

fattore_sfogo = 0.4 if sfoghi_val else 1.0
pressione_generata = (gas_efficace * moltiplicatore) * fattore_sfogo
pressione_limite = (spessore_val * 2.5) * (1.0 - (u_strutturale / 100.0))
if ancoraggio_val:
    pressione_limite *= 1.15

struttura_compromessa = pressione_generata > pressione_limite
ibns_attivato = ibns_val and (rilevato or pressione_generata > 10.0)

# --- Visualizzazione dei Risultati ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Report della Simulazione")
    if not struttura_compromessa:
        st.success("🟢 STRUTTURA INTEGRA: La blindatura e i sistemi di sfogo hanno retto l'onda d'urto.")
        st.info("💰 VALORI PROTETTI: Nessuna perdita di contante.")
    else:
        st.error("🔴 CEDIMENTO STRUTTURALE: La cassaforte si è aperta o si è squarciata.")
        if ibns_attivato:
            st.warning("🟡 BANCONOTE MACCHIATE: Il denaro è inservibile per i ladri grazie all'IBNS.")
        else:
            st.error("💸 DENARO RUBATO: I ladri hanno asportato contanti integri.")
            
    st.metric("Pressione Generata", f"{pressione_generata:.2f} bar")
    st.metric("Soglia Limite Struttura", f"{pressione_limite:.2f} bar")

with col2:
    st.subheader("📈 Grafico Prestazioni")
    fig_perf = disegna_grafico_prestazioni(spessore_val, sfoghi_val, sensore_val, tempo_val, nebbiogeno_val, saturazione_val, tipo_gas_val, gas_qty_val)
    st.pyplot(fig_perf)

st.markdown("---")
st.subheader("💰 Analisi Costi Stimati di Implementazione")
fig_costi = disegna_grafico_costi(spessore_val, sfoghi_val, sensore_val, tempo_val, ibns_val, nebbiogeno_val, saturazione_val)
st.pyplot(fig_costi)