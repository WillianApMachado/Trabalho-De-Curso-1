import json
from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from influxdb_client import InfluxDBClient



def home_view(request):
    return render(request, 'core/home.html')

def mapa_view(request):
    return render(request, 'core/mapa.html')

def status_view(request):
    return render(request, 'core/status.html')

def ocorrencias_view(request):
    return render(request, 'core/ocorrencias.html')

def login_view(request):
    return render(request, 'core/login.html')

def cadastro_view(request):
    return render(request, 'core/cadastro.html')


def api_telemetria_live(request, veiculo_id):
    try:
        client    = InfluxDBClient(
            url=settings.INFLUX_URL,
            token=settings.INFLUX_TOKEN,
            org=settings.INFLUX_ORG
        )
        query_api = client.query_api()

        query = f'''
            from(bucket: "{settings.INFLUX_BUCKET}")
                |> range(start: -1h)
                |> filter(fn: (r) => r["_measurement"] == "telemetria")
                |> filter(fn: (r) => r["veiculo_id"] == "{veiculo_id}")
                |> last()
        '''

        result = {"lat": None, "lon": None, "peso": None}

        tables = query_api.query(query)
        for table in tables:
            for record in table.records:
                if record.get_field() == "latitude":
                    result["lat"] = record.get_value()
                if record.get_field() == "longitude":
                    result["lon"] = record.get_value()
                if record.get_field() == "peso_kg":
                    result["peso"] = record.get_value()

        client.close()

        if result["lat"] is None:
            return JsonResponse({"erro": "Sem dados recentes para este veículo."}, status=404)

        return JsonResponse(result)

    except Exception as e:
        return JsonResponse({"erro": str(e)}, status=500)



def api_status_bairro(request, bairro):
    try:
        with connection.cursor() as cur:

            cur.execute("""
                SELECT valor_ico, total_coletas, coletas_conformes, periodo_referencia
                FROM ico
                WHERE bairro ILIKE %s
                ORDER BY gerado_em DESC
                LIMIT 1
            """, [bairro])
            ico_row = cur.fetchone()

            if not ico_row:
                return JsonResponse({"erro": "Bairro não encontrado no banco de dados."}, status=404)

            valor_ico = float(ico_row[0])
            total     = ico_row[1]
            conformes = ico_row[2]
            anomalias = total - conformes
            periodo   = ico_row[3]

            cur.execute("""
                SELECT c.data_inicio, c.peso_total_kg, a.tipo
                FROM coleta c
                JOIN rota r ON c.id_rota = r.id_rota
                LEFT JOIN anomalia a ON c.id_coleta = a.id_coleta
                WHERE r.bairro ILIKE %s
                ORDER BY c.data_inicio DESC
                LIMIT 6
            """, [bairro])
            coletas_rows = cur.fetchall()

            coletas = []
            for row in coletas_rows:
                dt_str = row[0].strftime("%d/%m %H:%M") if row[0] else "N/A"
                peso   = f"{row[1]}kg" if row[1] else "0kg"
                status = "anomalia detectada" if row[2] else "conforme"
                ok     = False if row[2] else True
                coletas.append({
                    "data":   dt_str,
                    "peso":   peso,
                    "status": status,
                    "ok":     ok
                })

            return JsonResponse({
                "nome":      bairro.title(),
                "ico":       valor_ico,
                "total":     total,
                "conformes": conformes,
                "anomalias": anomalias,
                "periodo":   periodo,
                "coletas":   coletas
            })

    except Exception as e:
        return JsonResponse({"erro": f"Falha no Banco de Dados: {str(e)}"}, status=500)



def api_listar_ocorrencias(request):
    try:
        with connection.cursor() as cur:
            cur.execute("""
                SELECT id_ocorrencia, bairro, descricao, data_registro, status
                FROM ocorrencia
                ORDER BY data_registro DESC
                LIMIT 20
            """)
            rows = cur.fetchall()

        ocorrencias = []
        for row in rows:
            partes = row[1].split(" — ", 1)
            ocorrencias.append({
                "bairro":  partes[0] if len(partes) > 0 else row[1],
                "tipo":    partes[1] if len(partes) > 1 else "Irregularidade",
                "desc":    row[2],
                "data":    row[3].strftime("%d/%m/%Y %H:%M"),
                "status":  row[4],
            })

        return JsonResponse({"ocorrencias": ocorrencias})

    except Exception as e:
        return JsonResponse({"erro": str(e)}, status=500)


@csrf_exempt
def api_criar_ocorrencia(request):
    if request.method != 'POST':
        return JsonResponse({"erro": "Método não permitido."}, status=405)

    try:
        body   = json.loads(request.body)
        bairro = body.get("bairro", "").strip()
        tipo   = body.get("tipo", "").strip()
        desc   = body.get("descricao", "").strip()

        if not bairro or not desc:
            return JsonResponse({"erro": "Bairro e descrição são obrigatórios."}, status=400)

        with connection.cursor() as cur:
            cur.execute("""
                INSERT INTO ocorrencia (bairro, descricao, data_registro, status)
                VALUES (%s, %s, NOW(), 'aberta')
                RETURNING id_ocorrencia, data_registro
            """, [f"{bairro} — {tipo}", desc])
            row = cur.fetchone()
            connection.connection.commit()

        return JsonResponse({
            "sucesso": True,
            "id":      row[0],
            "data":    row[1].strftime("%d/%m/%Y %H:%M")
        })

    except Exception as e:
        return JsonResponse({"erro": str(e)}, status=500)