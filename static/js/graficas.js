let currentOSGraficas = 'windows';
let pieChart = null;
let barChart = null;

// Inicialización cuando se carga la página
document.addEventListener('DOMContentLoaded', function() {
    // Configurar eventos de botones OS
    document.getElementById('windowsBtnGraficas').addEventListener('click', function() {
        switchOSGraficas('windows');
    });
    
    document.getElementById('linuxBtnGraficas').addEventListener('click', function() {
        switchOSGraficas('linux');
    });
    
    // Cargar datos iniciales
    cargarDatosGraficas();
});

// Cambiar entre Windows y Linux en la vista de gráficas
function switchOSGraficas(os) {
    currentOSGraficas = os;
    
    // Actualizar botones activos
    document.getElementById('windowsBtnGraficas').classList.toggle('active', os === 'windows');
    document.getElementById('linuxBtnGraficas').classList.toggle('active', os === 'linux');
    
    // Recargar gráficas
    cargarDatosGraficas();
}

// Cargar datos para las gráficas
async function cargarDatosGraficas() {
    try {
        // Mostrar indicador de carga
        document.getElementById('statsContainer').innerHTML = '<div class="loading-graficas">Cargando estadísticas...</div>';
        
        // Cargar datos de la gráfica de pastel
        const responsePastel = await fetch(`/${currentOSGraficas}/datos-grafica`);
        const datosPastel = await responsePastel.json();
        
        // Cargar datos de la gráfica de barras
        const responseBarras = await fetch(`/${currentOSGraficas}/datos-barras-equipos`);
        const datosBarras = await responseBarras.json();
        
        // Actualizar estadísticas
        actualizarEstadisticas(datosPastel);
        
        // Actualizar gráficas
        actualizarGraficaPastel(datosPastel);
        actualizarGraficaBarras(datosBarras);
        
        // Actualizar badges
        actualizarBadgesGraficas();
        
    } catch (error) {
        console.error('Error cargando datos para gráficas:', error);
        document.getElementById('statsContainer').innerHTML = '<div class="error-message">Error cargando datos</div>';
    }
}

// Actualizar estadísticas
function actualizarEstadisticas(datosPastel) {
    const total = datosPastel.alto_riesgo + datosPastel.medio_riesgo + datosPastel.bajo_riesgo;
    
    document.getElementById('statsContainer').innerHTML = `
        <div class="stat-card">
            <div>Alto Riesgo</div>
            <div class="stat-value stat-alto">${datosPastel.alto_riesgo}</div>
            <div>Eventos críticos</div>
        </div>
        <div class="stat-card">
            <div>Medio Riesgo</div>
            <div class="stat-value stat-medio">${datosPastel.medio_riesgo}</div>
            <div>Eventos importantes</div>
        </div>
        <div class="stat-card">
            <div>Bajo Riesgo</div>
            <div class="stat-value stat-bajo">${datosPastel.bajo_riesgo}</div>
            <div>Eventos informativos</div>
        </div>
        <div class="stat-card">
            <div>Total</div>
            <div class="stat-value stat-total">${total}</div>
            <div>Eventos registrados</div>
        </div>
    `;
}

// Actualizar gráfica de pastel
function actualizarGraficaPastel(datos) {
    const ctx = document.getElementById('graficoPastel').getContext('2d');
    
    // Destruir gráfica anterior si existe
    if (pieChart) {
        pieChart.destroy();
    }
    
    pieChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Alto Riesgo', 'Medio Riesgo', 'Bajo Riesgo'],
            datasets: [{
                data: [datos.alto_riesgo, datos.medio_riesgo, datos.bajo_riesgo],
                backgroundColor: [
                    'rgba(231, 76, 60, 0.8)',   // Rojo para alto riesgo
                    'rgba(243, 156, 18, 0.8)',  // Naranja para medio riesgo
                    'rgba(39, 174, 96, 0.8)'    // Verde para bajo riesgo
                ],
                borderColor: [
                    'rgba(231, 76, 60, 1)',
                    'rgba(243, 156, 18, 1)',
                    'rgba(39, 174, 96, 1)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: {
                            size: 14
                        },
                        padding: 20
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.raw || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = Math.round((value / total) * 100);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            },
            cutout: '60%'
        }
    });
}

// Actualizar gráfica de barras
function actualizarGraficaBarras(datos) {
    const ctx = document.getElementById('graficoBarras').getContext('2d');
    
    // Ordenar datos por total (descendente) y tomar los primeros 20
    const datosOrdenados = [...datos].sort((a, b) => b.total - a.total).slice(0, 20);
    
    // Destruir gráfica anterior si existe
    if (barChart) {
        barChart.destroy();
    }
    
    barChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: datosOrdenados.map(item => item.equipo),
            datasets: [
                {
                    label: 'Alto Riesgo',
                    data: datosOrdenados.map(item => item.alto),
                    backgroundColor: 'rgba(231, 76, 60, 0.8)',
                    borderColor: 'rgba(231, 76, 60, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Medio Riesgo',
                    data: datosOrdenados.map(item => item.medio),
                    backgroundColor: 'rgba(243, 156, 18, 0.8)',
                    borderColor: 'rgba(243, 156, 18, 1)',
                    borderWidth: 1
                },
                {
                    label: 'Bajo Riesgo',
                    data: datosOrdenados.map(item => item.bajo),
                    backgroundColor: 'rgba(39, 174, 96, 0.8)',
                    borderColor: 'rgba(39, 174, 96, 1)',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    stacked: true,
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45
                    }
                },
                y: {
                    stacked: true,
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Cantidad de Logs'
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            }
        }
    });
}

// Actualizar badges en la vista de gráficas
function actualizarBadgesGraficas() {
    // Obtener datos de anomalías para ambos sistemas
    Promise.all([
        fetch('/windows/analizar').then(r => r.json()),
        fetch('/linux/analizar').then(r => r.json())
    ]).then(([windowsData, linuxData]) => {
        const windowsAnomalias = windowsData.filter(item => tieneAnomalias(item)).length;
        const linuxAnomalias = linuxData.filter(item => tieneAnomalias(item)).length;
        
        // Actualizar badges
        actualizarBadge('windowsBadgeGraficas', windowsAnomalias);
        actualizarBadge('linuxBadgeGraficas', linuxAnomalias);
    }).catch(error => {
        console.error('Error actualizando badges:', error);
    });
}

// Función auxiliar para determinar si hay anomalías
function tieneAnomalias(item) {
    return item.estados_por_equipo.some(equipo => 
        equipo.estados.some(estado => 
            estado.toLowerCase().includes("anomalía detectada")
        )
    );
}

// Actualizar un badge específico
function actualizarBadge(badgeId, count) {
    const badge = document.getElementById(badgeId);
    if (badge) {
        badge.textContent = count > 0 ? count : '';
        badge.style.display = count > 0 ? 'inline-block' : 'none';
    }
}

// Recargar datos cada 30 segundos
setInterval(cargarDatosGraficas, 30000);