# simulator.py
import os
import django


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rsu_project.settings')
django.setup()


import time
import random
import requests
from datetime import datetime
from influxdb_client import Point, WritePrecision
from database import get_pg_connection, get_influx_client
from django.conf import settings


WAYPOINTS = [
    [-46.7431, -23.2822], [-46.7398, -23.2810], [-46.7370, -23.2798],
    [-46.7345, -23.2785], [-46.7320, -23.2770], [-46.7300, -23.2758],
    [-46.7280, -23.2745], [-46.7310, -23.2760], [-46.7340, -23.2775],
    [-46.7370, -23.2790], [-46.7400, -23.2808], [-46.7431, -23.2822],
]

VEICULO_ID      = "CAM-102"
PG_ID_VEICULO   = 1          
PG_ID_ROTA      = 1          
CAPACIDADE_MAX  = 8000.0
INTERVALO_SEG   = 3
PESO_MIN_PARADA = 180
PESO_MAX_PARADA = 420

# Instancia clientes de DB
influx_client, write_api = get_influx_client()

def buscar_rota_real():
    print("Buscando rota real via OpenRouteService...")
    url     = "https://api.openrouteservice.org/v2/directions/driving-hgv/geojson"
    headers = {"Authorization": settings.ORS_KEY, "Content-Type": "application/json"}
    body    = {"coordinates": WAYPOINTS, "instructions": False}

    resp = requests.post(url, json=body, headers=headers)
    if resp.status_code != 200:
        print(f"Erro ORS ({resp.status_code}): {resp.text}")
        print("Usando waypoints diretos como fallback...")
        return [(-w[1], w[0]) for w in WAYPOINTS]

    coords = resp.json()["features"][0]["geometry"]["coordinates"]
    rota   = [(c[1], c[0]) for c in coords]
    print(f"Rota carregada: {len(rota)} pontos GPS reais.\n")
    return rota

def enviar_influx(lat, lon, peso, idx, total):
    point = (
        Point("telemetria")
        .tag("veiculo_id", VEICULO_ID)
        .field("latitude",  lat)
        .field("longitude", lon)
        .field("peso_kg",   round(peso, 2))
        .time(datetime.utcnow(), WritePrecision.NS)
    )
    write_api.write(bucket=settings.INFLUX_BUCKET, org=settings.INFLUX_ORG, record=point)

    barra = "█" * int((peso / CAPACIDADE_MAX) * 20)
    print(
        f"[{datetime.now().strftime('%H:%M:%S')}] "
        f"Ponto {idx+1:03d}/{total} | "
        f"({lat:.5f}, {lon:.5f}) | "
        f"{peso:.0f}kg [{barra:<20}] {peso/CAPACIDADE_MAX*100:.1f}%"
    )

def salvar_postgresql(data_inicio, data_fim, peso_total, paradas, anomalias):
    print("\nConectando ao PostgreSQL...")
    conn = get_pg_connection()
    cur  = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO coleta (id_veiculo, id_rota, data_inicio, data_fim, status, peso_total_kg)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id_coleta
        """, (PG_ID_VEICULO, PG_ID_ROTA, data_inicio, data_fim, 'concluida', round(peso_total, 2)))
        id_coleta = cur.fetchone()[0]
        print(f"  Coleta registrada → id_coleta = {id_coleta}")

        for a in anomalias:
            cur.execute("""
                INSERT INTO anomalia (id_coleta, tipo, score_anomalia, algoritmo_usado, detectado_em)
                VALUES (%s, %s, %s, %s, %s)
            """, (id_coleta, a["tipo"], a["score"], a["algoritmo"], a["detectado_em"]))
            print(f"  Anomalia registrada → tipo: {a['tipo']} | score: {a['score']}")

        periodo = data_inicio.strftime("%Y-%m")
        cur.execute("""
            SELECT COUNT(*) FROM coleta WHERE id_rota = %s AND date_trunc('month', data_inicio) = date_trunc('month', %s::timestamp) AND status = 'concluida'
        """, (PG_ID_ROTA, data_inicio))
        total_coletas = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(DISTINCT c.id_coleta) FROM coleta c
            LEFT JOIN anomalia a ON a.id_coleta = c.id_coleta
            WHERE c.id_rota = %s AND date_trunc('month', c.data_inicio) = date_trunc('month', %s::timestamp) AND c.status = 'concluida' AND a.id_anomalia IS NULL
        """, (PG_ID_ROTA, data_inicio))
        coletas_conformes = cur.fetchone()[0]

        valor_ico = round((coletas_conformes / total_coletas * 100), 2) if total_coletas > 0 else 100.0

        cur.execute("""
            INSERT INTO ico (bairro, periodo_referencia, total_coletas, coletas_conformes, valor_ico)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (bairro, periodo_referencia)
            DO UPDATE SET total_coletas = EXCLUDED.total_coletas, coletas_conformes = EXCLUDED.coletas_conformes, valor_ico = EXCLUDED.valor_ico, gerado_em = NOW()
        """, ('Francisco Morato', periodo, total_coletas, coletas_conformes, valor_ico))

        print(f"  ICO atualizado → {periodo} | {coletas_conformes}/{total_coletas} | ICO = {valor_ico}")
        conn.commit()
        print("\n  Todos os dados persistidos com sucesso no PostgreSQL.")

    except Exception as e:
        conn.rollback()
        print(f"  [ERRO PostgreSQL] {e}")
    finally:
        cur.close()
        conn.close()
#Função que simula a detecção de anomalias 
def detectar_anomalia(peso_atual, peso_anterior, parada):
    anomalias = []
    variacao = abs(peso_atual - peso_anterior)
    if variacao > 400:
        score = round(random.uniform(0.75, 0.98), 4)
        anomalias.append({
            "tipo": "pesagem_irregular",
            "score": score,
            "algoritmo": "Isolation Forest",
            "detectado_em": datetime.utcnow(),
        })
        print(f"  ⚠ Anomalia detectada na parada #{parada} | variação: {variacao:.0f}kg | score: {score}")
    return anomalias

def simular():
    rota  = buscar_rota_real()
    total = len(rota)

    print("═" * 60)
    print(f"  SIMULAÇÃO INICIADA — {VEICULO_ID}")
    print(f"  Francisco Morato / SP")
    print(f"  Pontos na rota : {total}")
    print(f"  Capacidade     : {CAPACIDADE_MAX:.0f} kg")
    print("═" * 60 + "\n")

    peso = 0.0
    peso_anterior = 0.0
    paradas = 0
    prox_parada = random.randint(8, 15)
    anomalias = []
    data_inicio = datetime.utcnow()

    for idx, (lat, lon) in enumerate(rota):
        if idx > 0 and idx % prox_parada == 0:
            coleta = random.uniform(PESO_MIN_PARADA, PESO_MAX_PARADA)
            if peso + coleta > CAPACIDADE_MAX:
                print("\n  ⚠ Capacidade máxima atingida. Retornando ao depósito.\n")
                break
            peso_anterior = peso
            peso += coleta
            paradas += 1
            prox_parada = random.randint(8, 15)
            print(f"\n  [PARADA #{paradas}] +{coleta:.0f}kg | total: {peso:.0f}kg\n")
            anomalias += detectar_anomalia(peso, peso_anterior, paradas)

        lat_r = lat + random.uniform(-0.00004, 0.00004)
        lon_r = lon + random.uniform(-0.00004, 0.00004)

        try:
            enviar_influx(lat_r, lon_r, peso, idx, total)
        except Exception as e:
            print(f"  [ERRO InfluxDB] {e}")

        time.sleep(INTERVALO_SEG)

    data_fim = datetime.utcnow()

    print("\n" + "═" * 60)
    print(f"  ROTA CONCLUÍDA")
    print(f"  Duração        : {(data_fim - data_inicio).seconds // 60} min")
    print(f"  Total coletado : {peso:.1f} kg")
    print(f"  Paradas        : {paradas}")
    print(f"  Anomalias      : {len(anomalias)}")
    print(f"  Ocupação final : {(peso / CAPACIDADE_MAX * 100):.1f}%")
    print("═" * 60)

    salvar_postgresql(data_inicio, data_fim, peso, paradas, anomalias)
    influx_client.close()
    print("\nSimulação encerrada.")

if __name__ == "__main__":
    simular()