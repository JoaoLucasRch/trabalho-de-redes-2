import pandas as pd
import matplotlib.pyplot as plt
import os

# ==========================================
# CONFIGURAÇÕES
# ==========================================
NUM_USUARIOS = 5
IDS_USUARIOS = list(range(NUM_USUARIOS))

# Cores para os gráficos
COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
plt.style.use('ggplot')

def ler_arquivo(filename):
    """Lê arquivo TXT e retorna DataFrame ou None"""
    if not os.path.exists(filename):
        return None
    try:
        # Lê assumindo separação por espaço ou quebra de linha
        df = pd.read_csv(filename, sep=r'\s+', header=None)
        return df.iloc[:, -1] # Retorna última coluna
    except:
        return None

def calcular_mos(psnr_series):
    """Converte uma série de valores PSNR para MOS (Escala 1-5)"""
    def map_val(psnr):
        if psnr >= 37: return 5
        elif psnr >= 31: return 4
        elif psnr >= 25: return 3
        elif psnr >= 20: return 2
        else: return 1
    return psnr_series.apply(map_val)

def gerar_graficos():
    # 1. Gráficos Padrão (Delay, Loss, Throughput, PSNR Original)
    FILE_TYPES = {
        'psnr': ('Qualidade de Vídeo (PSNR)', 'PSNR (dB)'),
        'delay_recv': ('Atraso de Recepção (Delay)', 'Delay (ms)'),
        'loss_recv': ('Perda de Pacotes (Loss)', 'Perda (%)'),
        'rate_r_recv': ('Taxa de Recebimento (Throughput)', 'Taxa (kbps/Mbps)')
    }

    # Gera os gráficos padrão
    for prefix, (title, ylabel) in FILE_TYPES.items():
        plt.figure(figsize=(10, 6))
        tem_dados = False
        
        for ue in IDS_USUARIOS:
            data = ler_arquivo(f"{prefix}_ue{ue}.txt")
            if data is not None:
                tem_dados = True
                if len(data) > 5: # Série temporal
                    plt.plot(data.index, data.values, label=f'UE {ue}', lw=1.5)
                else: # Barra única (média)
                    plt.bar(f'UE {ue}', data.mean(), color=COLORS[ue])

        if tem_dados:
            plt.title(title)
            plt.ylabel(ylabel)
            if prefix == 'psnr' or len(data) > 5: # Legenda apenas para séries
                plt.legend()
                plt.xlabel('Quadros/Tempo')
            plt.savefig(f'grafico_{prefix}.png', bbox_inches='tight')
            plt.close()
            print(f"Gerado: grafico_{prefix}.png")

    # 2. Gráfico Específico de MOS (Derivado do PSNR)
    plt.figure(figsize=(10, 6))
    tem_mos = False
    
    for ue in IDS_USUARIOS:
        # Tenta ler o PSNR para converter
        data = ler_arquivo(f"psnr_ue{ue}.txt")
        if data is not None:
            tem_mos = True
            mos_data = calcular_mos(data)
            plt.plot(mos_data.index, mos_data.values, label=f'UE {ue}', lw=1.5)
    
    if tem_mos:
        plt.title('Qualidade Estimada (MOS)')
        plt.ylabel('MOS (1-5)')
        plt.xlabel('Quadros')
        plt.yticks([1, 2, 3, 4, 5], ['1 (Ruim)', '2', '3', '4', '5 (Exc)'])
        plt.legend()
        plt.grid(True, axis='y', linestyle='--')
        plt.savefig('grafico_mos_calculado.png', bbox_inches='tight')
        plt.close()
        print("Gerado: grafico_mos_calculado.png")

if __name__ == "__main__":
    gerar_graficos()