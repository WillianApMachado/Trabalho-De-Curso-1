// js/api.js
// Todas as chamadas passam pelo backend Django — nenhum token exposto aqui

const BACKEND_URL = "http://localhost:8000";

// ── Telemetria via Django (Django consulta InfluxDB internamente) ──
async function getUltimaTelemetria(veiculoId) {
    try {
        const response = await fetch(`${BACKEND_URL}/api/telemetria/${veiculoId}/`);
        const data = await response.json();
        if (data.erro) {
            console.warn("⚠️ Sem dados recentes:", data.erro);
            return null;
        }
        return data;
    } catch (e) {
        console.error("❌ Erro ao buscar telemetria:", e);
        return null;
    }
}

// ── Status por bairro via Django (Django consulta PostgreSQL) ──
async function getStatusBairroPostgres(nomeBairro) {
    try {
        const response = await fetch(`${BACKEND_URL}/api/status/${encodeURIComponent(nomeBairro)}/`);
        const data = await response.json();
        if (data.erro) throw new Error(data.erro);
        return data;
    } catch (error) {
        console.error("❌ Erro na API Backend:", error);
        return null;
    }
}