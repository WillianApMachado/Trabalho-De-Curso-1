// js/ocorrencias.js

let ocorrencias = [];

async function carregarOcorrencias() {
    try {
        const response = await fetch(`${BACKEND_URL}/api/ocorrencias/`);
        const data     = await response.json();

        if (data.ocorrencias) {
            ocorrencias = data.ocorrencias;
            renderOcorrencias();
        }
    } catch (e) {
        console.error("Erro ao carregar ocorrências:", e);
    }
}

function renderOcorrencias() {
    const container = document.getElementById('oco-list');
    if (!container) return;

    const statusLabel = {
        aberta:     'Aberta',
        em_analise: 'Em análise',
        resolvida:  'Resolvida'
    };

    if (ocorrencias.length === 0) {
        container.innerHTML = '<p style="color:var(--muted);font-size:13px">Nenhuma ocorrência registrada ainda.</p>';
        return;
    }

    container.innerHTML = ocorrencias.map(o => `
        <div class="oco-item ${o.status}">
            <div class="oco-top">
                <div class="oco-bairro">${o.bairro}</div>
                <span class="badge ${o.status === 'resolvida' ? 'ok' : o.status === 'em_analise' ? '' : 'warn'}"
                      style="${o.status === 'em_analise' ? 'background:rgba(0,229,255,0.1);color:var(--accent);border-color:rgba(0,229,255,0.3)' : ''}">
                    ${statusLabel[o.status] || o.status}
                </span>
            </div>
            <div class="oco-desc"><strong>${o.tipo}</strong> — ${o.desc}</div>
            <div class="oco-date">${o.data}</div>
        </div>
    `).join('');
}

async function enviarOcorrencia() {
    const bairroInput = document.getElementById('oco-bairro');
    const tipoInput   = document.getElementById('oco-tipo');
    const descInput   = document.getElementById('oco-desc');

    if (!bairroInput || !descInput) return;

    const bairro = bairroInput.value.trim();
    const tipo   = tipoInput ? tipoInput.value : 'Irregularidade';
    const desc   = descInput.value.trim();

    if (!bairro || !desc) {
        mostrarToast('Preencha o bairro e a descrição');
        return;
    }

    try {
        const response = await fetch(`${BACKEND_URL}/api/ocorrencias/criar/`, {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ bairro, tipo, descricao: desc }),
        });

        const data = await response.json();

        if (data.sucesso) {
            bairroInput.value = '';
            descInput.value   = '';
            mostrarToast('Ocorrência registrada com sucesso!');
            await carregarOcorrencias();
        } else {
            mostrarToast(data.erro || 'Erro ao registrar ocorrência.');
        }
    } catch (e) {
        console.error("Erro ao enviar ocorrência:", e);
        mostrarToast('Erro ao conectar com o servidor.');
    }
}