// js/mapa.js

let mapIniciado = false;
let trackerInterval = null;
let leafletMap = null;
let truckMarker = null;
let truckTrail = null;
let trailCoords = [];

function iniciarMapa() {
    if (mapIniciado) return;
    mapIniciado = true;

    setTimeout(() => {
        const container = document.getElementById('map-leaflet');
        if (!container) return;

        leafletMap = L.map('map-leaflet').setView([-23.2822, -46.7431], 15);

        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '© OpenStreetMap'
        }).addTo(leafletMap);

        const icon = L.divIcon({
            className: '',
            html: `<div style="background:#00e5ff;width:32px;height:32px;border-radius:8px;border:2px solid #fff;display:flex;align-items:center;justify-content:center;box-shadow:0 0 16px rgba(0,229,255,0.5);font-size:16px;">🚛</div>`,
            iconSize: [32, 32],
            iconAnchor: [16, 16]
        });

        truckMarker = L.marker([-23.2822, -46.7431], { icon }).addTo(leafletMap);

        // linha de rastro do trajeto percorrido
        truckTrail = L.polyline([], {
            color: '#00e5ff',
            weight: 3,
            opacity: 0.6,
            dashArray: '5, 10'
        }).addTo(leafletMap);

        if (trackerInterval) clearInterval(trackerInterval);

        trackerInterval = setInterval(async () => {
            try {
                const telemetria = await getUltimaTelemetria("CAM-102");

                if (telemetria && telemetria.lat && telemetria.lon && telemetria.peso !== null) {
                    const novaPos = [telemetria.lat, telemetria.lon];

                    truckMarker.setLatLng(novaPos);
                    leafletMap.panTo(novaPos);

                    // evita duplicar o último ponto no rastro
                    const ultimo = trailCoords[trailCoords.length - 1];
                    if (!ultimo || ultimo[0] !== novaPos[0] || ultimo[1] !== novaPos[1]) {
                        trailCoords.push(novaPos);
                        truckTrail.setLatLngs(trailCoords);
                    }

                    // atualiza hud
                    const elHudTag     = document.getElementById('hud-tag-peso');
                    const elHudPeso    = document.getElementById('hud-peso');
                    const elHudOcupacao = document.getElementById('hud-ocupacao');

                    if (elHudTag)  elHudTag.textContent  = `CAM-102 · ${telemetria.peso.toFixed(1)} kg`;
                    if (elHudPeso) elHudPeso.textContent = `${telemetria.peso.toFixed(1)} kg`;

                    if (elHudOcupacao) {
                        const ocupacao = ((telemetria.peso / 8000) * 100).toFixed(1);
                        elHudOcupacao.textContent = `${ocupacao}%`;

                        // cor muda conforme nível de ocupação
                        if (ocupacao > 90)      elHudOcupacao.style.color = 'var(--red)';
                        else if (ocupacao > 70) elHudOcupacao.style.color = 'var(--yellow)';
                        else                    elHudOcupacao.style.color = 'var(--accent)';
                    }
                }
            } catch (erro) {
                console.error("erro no loop do mapa:", erro);
            }
        }, 2500);

    }, 200);
}