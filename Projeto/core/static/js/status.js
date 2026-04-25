// js/status.js

async function buscarBairro() {
    const input = document.getElementById('search-bairro');
    if (!input) return;

    const q = input.value.trim();
    if (!q) {
        mostrarToast('Digite o nome do bairro');
        return;
    }

    const card = document.getElementById('result-card');
    mostrarToast('Consultando banco de dados...');

    const dados = await getStatusBairroPostgres(q);

    if (!dados || dados.erro) {
        mostrarToast(dados ? dados.erro : 'Erro ao conectar no banco de dados.');
        if (card) card.classList.remove('visible');
        return;
    }

    // cor e label do ico variam conforme conformidade
    const cor   = dados.ico >= 80 ? '#00c896' : dados.ico >= 60 ? '#ffc107' : '#ff4757';
    const label = dados.ico >= 80 ? 'Conforme' : dados.ico >= 60 ? 'Atenção' : 'Crítico';
    const cls   = dados.ico >= 80 ? 'ok' : dados.ico >= 60 ? 'warn' : 'danger';

    document.getElementById('res-nome').textContent    = dados.nome;
    document.getElementById('res-periodo').textContent = dados.periodo;
    document.getElementById('res-badge').textContent   = label;
    document.getElementById('res-badge').className     = 'badge ' + cls;
    document.getElementById('res-total').textContent   = dados.total;
    document.getElementById('res-conf').textContent    = dados.conformes;
    document.getElementById('res-anom').textContent    = dados.anomalias;
    document.getElementById('res-val').textContent     = dados.ico + '%';

    const bar = document.getElementById('res-bar');
    bar.style.width      = '0%';
    bar.style.background = cor;
    setTimeout(() => bar.style.width = dados.ico + '%', 100);

    const lista = document.getElementById('res-coletas');
    lista.innerHTML = dados.coletas.map(c => `
        <div class="coleta-item ${c.ok ? '' : 'anomalia'}">
            <div class="coleta-date">${c.data}</div>
            <div class="coleta-peso">${c.peso}</div>
            <div class="coleta-status">${c.status}</div>
        </div>
    `).join('');

    card.classList.add('visible');
}