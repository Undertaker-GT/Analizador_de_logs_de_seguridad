let currentOS = 'windows';
let pieChart = null;
let barChart = null;

// Contadores separados para anomalías de cada OS
let contadoresAnomalias = {
    windows: 0,
    linux: 0
};

window.addEventListener("DOMContentLoaded", () => {
    console.log("DOM cargado - Inicializando eventos"); // Debug

    // ============================
    // Inicialización de eventos
    // ============================
    
    // Botón Windows
    document.getElementById('windowsBtn').addEventListener('click', function() {
        console.log("Cambiando a Windows"); // Debug
        currentOS = 'windows';
        document.getElementById('windowsBtn').classList.add('active');
        document.getElementById('linuxBtn').classList.remove('active');

        document.getElementById('headerFiltroGroup').classList.remove('oculto');
        document.getElementById('headerBibliotecaLinux').classList.add('oculto');

        if (document.getElementById('graphsContainer').classList.contains('visible')) {
            cargarGraficoPastel();
            cargarGraficoBarras();
        }
        document.getElementById('analizarBtn').click();
    });

    // Botón "Más Información" en Biblioteca Linux
    const btnInfoPRI = document.getElementById("btnInfoPRI");
    if (btnInfoPRI) {
        btnInfoPRI.addEventListener("click", () => {
            window.open(
                "https://techdocs.broadcom.com/us/en/symantec-security-software/identity-security/privileged-access-manager/4-1/reference/messages-and-log-formats/syslog-message-formats/syslog-priority-facility-severity-grid.html",
                "_blank"
            );
        });
    }



    // Botón Linux
    document.getElementById('linuxBtn').addEventListener('click', function() {
        console.log("Cambiando a Linux"); // Debug
        currentOS = 'linux';
        document.getElementById('linuxBtn').classList.add('active');
        document.getElementById('windowsBtn').classList.remove('active');

        document.getElementById('headerFiltroGroup').classList.add('oculto');
        document.getElementById('headerBibliotecaLinux').classList.remove('oculto');

        if (document.getElementById('graphsContainer').classList.contains('visible')) {
            cargarGraficoPastel();
            cargarGraficoBarras();
        }
        document.getElementById('analizarBtn').click();
    });



    // Botón Analizar
    document.getElementById("analizarBtn").addEventListener("click", analizarLogs);

    // ============================
    // Configuración inicial
    // ============================
    document.getElementById('windowsBtn').classList.add('active');
    document.getElementById('linuxBtn').classList.remove('active');
    document.getElementById('headerFiltroGroup').classList.remove('oculto');
    document.getElementById('headerBibliotecaLinux').classList.add('oculto');

    // Lanzar análisis inicial de Windows
    document.getElementById("analizarBtn").click();

    // También lanzar análisis de Linux en segundo plano (solo badge)
    fetch('/linux/analizar')
    .then(r => r.json())
    .then(data => {
        const totalAnomaliasLinux = data.filter(item => tieneAnomalias(item)).length;
        contadoresAnomalias.linux = totalAnomaliasLinux;
        actualizarBadges();
    })
    .catch(err => console.error("Error cargando Linux inicial:", err));
});

// ============================
// Función principal de análisis
// ============================
async function analizarLogs() {
    const resultadosDiv = document.getElementById("resultados");
    resultadosDiv.innerHTML = `
        <h2>Resultados del Análisis</h2>
        <div id="resultadosScroll"><div class="loading">Analizando logs...</div></div>
    `;

    
    try {
        const response = await fetch(`/${currentOS}/analizar`);
        const data = await response.json();
        
        const filtroEstado = document.getElementById("filtroEstado").value;
        const filtroCodigo = document.getElementById("filtroCodigo").value.trim();
        const filtroEquipo = document.getElementById("filtroEquipo").value.trim().toLowerCase();
        const filtroIP = document.getElementById("filtroIP").value.trim().toLowerCase();
        const filtroDescripcion = document.getElementById("filtroDescripcion").value.trim().toLowerCase();
        
        const filtrarDatos = (items) => {
            return items.filter(item => {
                if (filtroCodigo && !item.codigo.toString().includes(filtroCodigo)) return false;
                if (filtroEquipo && !item.Equipos.some(equipo => equipo.toLowerCase().includes(filtroEquipo))) return false;
                if (filtroIP && !item.IPs.some(ip => ip.toLowerCase().includes(filtroIP))) return false;
                if (filtroDescripcion && !item.Descripciones.some(desc => desc.toLowerCase().includes(filtroDescripcion))) return false;
                
                if (filtroEstado !== "todos") {
                    if (filtroEstado === "seguridad" && !item.es_seguridad) {
                        return false;
                    } else {
                        const tieneEstado = item.estados_por_equipo.some(equipo => 
                            equipo.estados.some(estado => 
                                estado.toLowerCase().includes(filtroEstado.toLowerCase())
                            )
                        );
                        if (!tieneEstado) return false;
                    }
                }
                return true;
            });
        };
        
        const datosFiltrados = filtrarDatos(data);
        resultadosDiv.innerHTML = "<h2>Resultados del Análisis</h2><div id='resultadosScroll'></div>";
        const scrollDiv = document.getElementById("resultadosScroll");

        
        // Ordenar primero los que tienen anomalías
        datosFiltrados.sort((a, b) => {
            const aTiene = tieneAnomalias(a) ? 1 : 0;
            const bTiene = tieneAnomalias(b) ? 1 : 0;
            return bTiene - aTiene;
        });

        // Contar anomalías
        const totalAnomalias = datosFiltrados.filter(item => tieneAnomalias(item)).length;
        contadoresAnomalias[currentOS] = totalAnomalias;
        actualizarBadges();

        if (datosFiltrados.length === 0) {
            resultadosDiv.innerHTML += `
                <div class="no-results">
                    <p>No se encontraron resultados con los filtros aplicados.</p>
                </div>
            `;
            return;
        }
        
        datosFiltrados.forEach(item => {
            const logItem = document.createElement("div");
            logItem.className = "log-item";

            const estadoHTML = item.es_seguridad 
            ? `<div class="log-estado-resumen ${tieneAnomalias(item) ? 'anomalia' : 'normal'}">
                ${tieneAnomalias(item) ? '⚠️ Anomalía detectada' : ' Sin anomalías'}
            </div>` : '';

            let equiposList = "";
            for (let i = 0; i < Math.min(item.Equipos.length, 3); i++) {
                equiposList += `${item.Equipos[i]} (${item.IPs[i]}) [${item.AparicionesPorEquipo[i]}], `;
            }
            if (item.Equipos.length > 3) {
                equiposList += `y ${item.Equipos.length - 3} más...`;
            } else {
                equiposList = equiposList.slice(0, -2);
            }
            
            logItem.innerHTML = `
                <div class="log-header">
                    <span class="log-codigo" data-id="${item.codigo}">Código: ${item.codigo}</span>
                    <span class="log-apariciones">Total apariciones: ${item.apariciones}</span>
                </div>
                <div class="log-equipos">Equipos: ${equiposList}</div>
                <div class="log-descripcion">Descripciones: ${item.Descripciones.slice(0, 3).join(', ')}${item.Descripciones.length > 3 ? '...' : ''}</div>
                ${estadoHTML}
            `;
            
            scrollDiv.appendChild(logItem);
            
            const resumenDiv = logItem.querySelector(".log-estado-resumen");

            logItem.querySelector('.log-codigo').addEventListener('click', () => {
                if (resumenDiv && resumenDiv.classList.contains("solucionado")) {
                    console.log("⚠️ Evento ya solucionado. Bloqueando acceso al detalle.");
                    return; // 🚫 No se abre el modal
                }
                mostrarDetalles(item);
            });

        });
        
    } catch (error) {
        console.error("Error:", error);
        resultadosDiv.innerHTML = `
            <div class="error-message">
                <p>Ocurrió un error al obtener los datos.</p>
                <p><small>${error.message}</small></p>
            </div>
        `;
    }
}

// === BOTÓN LIMPIAR FILTROS ===
document.getElementById("limpiarFiltrosBtn").addEventListener("click", function () {
    console.log("🧹 Limpiando todos los filtros...");

    // Resetear los filtros a su estado base
    document.getElementById("filtroEstado").value = "todos";
    document.getElementById("filtroEquipo").value = "";
    document.getElementById("filtroIP").value = "";
    document.getElementById("filtroDescripcion").value = "";
    document.getElementById("filtroCodigo").value = "";

    // Si usas Select2, actualiza visualmente el select
    if ($("#filtroEstado").data('select2')) {
        $("#filtroEstado").trigger('change.select2');
    }

    // Mostrar mensaje de limpieza (opcional)
    const resultados = document.getElementById("resultadosScroll");
    resultados.innerHTML = "<p style='text-align:center;color:#777;'>Filtros limpiados. Analizando todos los registros...</p>";

    // 🔁 Ejecutar automáticamente el análisis base
    setTimeout(() => {
        document.getElementById("analizarBtn").click();
    }, 300);
});



// ============================
// Funciones auxiliares
// ============================
function tieneAnomalias(item) {
    return item.estados_por_equipo.some(equipo => 
        equipo.estados.some(estado => 
            estado.toLowerCase().includes("anomalía detectada")
        )
    );
}

function esNormal(item) {
    return item.estados_por_equipo.some(equipo => 
        equipo.estados.some(estado => 
            estado.toLowerCase().includes("sin anomalías")
        )
    );
}

// ============================
// Función auxiliar para armar URLs correctas según OS
// ============================
function getExportUrl(tipo, nivel, equipo, codigo, estado = null) {
    let baseUrl = "";
    if (nivel === "equipo") {
        baseUrl = currentOS === "windows"
            ? `/exportar/${tipo}/equipo/${equipo}/${codigo}`
            : `/linux/exportar/${tipo}/equipo/${equipo}/${codigo}`;
    } else if (nivel === "general") {
        baseUrl = currentOS === "windows"
            ? `/exportar/${tipo}/general/${codigo}`
            : `/linux/exportar/${tipo}/general/${codigo}`;
    }
    if (estado) {
        baseUrl += `?estado=${encodeURIComponent(estado)}`;
    }
    return baseUrl;
}

// ============================
// Función para mostrar detalles en el modal
// ============================
function mostrarDetalles(item) {
    const modal = document.getElementById("detalleModal");
    const modalContent = document.getElementById("modalContent");

    let equiposHTML = "";
    let estadosAcumulados = [];

    for (let i = 0; i < item.estados_por_equipo.length; i++) {
        const equipoData = item.estados_por_equipo[i];
        const apariciones = item.AparicionesPorEquipo[i];
        const descripcion = item.Descripciones[i] || "Sin descripción";

        const estadosHTML = equipoData.estados.map(estado => {
            const isError = estado.toLowerCase().includes("anomalía detectada");
            const icono = isError ? "🔴" : "🔵";
            const colorClass = isError ? "estado-x" : "estado-check";

            // 🔹 Si el estado es "Sin anomalías", no mostramos botón de Resuelto
            const botonHTML = isError ? `<button class="resolver-btn">Resuelto</button>` : "";

            return `
                <div class="estado-item ${colorClass}" data-equipo="${equipoData.equipo}" data-codigo="${item.codigo}">
                    <span class="estado-icon">${icono}</span>
                    <span class="estado-text">${estado}</span>
                    ${botonHTML}
                </div>
            `;
        }).join('');


        equipoData.estados.forEach(estado => estadosAcumulados.push(estado));

        equiposHTML += `
            <div class="detalle-card" data-equipo="${equipoData.equipo}">
                <div class="detalle-equipo">
                    <div class="detalle-item"><span class="detalle-label">Equipo:</span><span class="detalle-value">${equipoData.equipo} (${equipoData.ip})</span></div>
                    <div class="detalle-item"><span class="detalle-label">Apariciones:</span><span class="detalle-value">${apariciones}</span></div>
                    <div class="detalle-item"><span class="detalle-label">Log completo:</span><pre class="detalle-log">${descripcion}</pre></div>
                    <div class="detalle-estados">${estadosHTML}</div>
                    <div class="detalle-acciones">
                        <button onclick="window.open(getExportUrl('csv','equipo','${equipoData.equipo}','${item.codigo}'),'_blank')">📥 CSV Equipo</button>
                        <button onclick="window.open(getExportUrl('pdf','equipo','${equipoData.equipo}','${item.codigo}','${equipoData.estados.join(" | ")}'),'_blank')">📄 PDF Equipo</button>
                        <button class="btn-ojo" onclick="mostrarApariciones('${equipoData.equipo}','${item.codigo}')">👁️ Ver apariciones</button>
                    </div>
                </div>
            </div>
        `;


    }

    modalContent.innerHTML = `
        <div class="detalle-info-general">
            <div class="detalle-header">
                <div>
                    <div class="detalle-item"><span class="detalle-label">Código:</span><span class="detalle-value">${item.codigo}</span></div>
                    <div class="detalle-item"><span class="detalle-label">Total apariciones:</span><span class="detalle-value">${item.apariciones}</span></div>
                    <div class="detalle-item"><span class="detalle-label">Equipos afectados:</span><span class="detalle-value">${item.Equipos.length}</span></div>
                </div>
                <div class="detalle-acciones-general">
                    <button onclick="window.open(getExportUrl('csv','general','','${item.codigo}'),'_blank')">📥 CSV General</button>
                    <button onclick="window.open(getExportUrl('pdf','general','','${item.codigo}'),'_blank')">📄 PDF General</button>
                </div>
            </div>
        </div>
        <h3 class="detalle-subtitulo">Detalles por equipo</h3>
        <div class="detalle-equipos-container">${equiposHTML}</div>
    `;

    //Eventos "Resuelto"
    modal.querySelectorAll(".resolver-btn").forEach(btn => {
        btn.addEventListener("click", function() {
            const estadoItem = this.parentElement;
            const iconoSpan = estadoItem.querySelector(".estado-icon");
            const equipoCard = estadoItem.closest(".detalle-card"); // 🔹 contenedor del equipo

            // Cambiar ícono visual de estado (igual que antes)
            if (estadoItem.classList.contains("estado-x")) {
                estadoItem.classList.remove("estado-x");
                estadoItem.classList.add("estado-check");
                iconoSpan.textContent = "✅";
            } else {
                estadoItem.classList.remove("estado-check");
                estadoItem.classList.add("estado-x");
                iconoSpan.textContent = "❌";
            }

            // 🔹 Si el botón fue presionado y el estado ya está marcado como check,
            // eliminamos la tarjeta de ese equipo
            if (estadoItem.classList.contains("estado-check")) {
                // Animación suave antes de eliminar
                equipoCard.style.transition = "all 0.3s ease";
                equipoCard.style.opacity = "0";
                equipoCard.style.transform = "scale(0.97)";

                setTimeout(() => {
                    equipoCard.remove();

                    // Si ya no quedan equipos visibles, cerramos el modal
                    const quedan = modal.querySelectorAll(".detalle-equipo").length;
                    if (quedan === 0) {
                        modal.style.display = "none";
                    }
                }, 300);
            }

            // =============================
            // 🔸 Actualización de resumen
            // =============================
            const equiposEstado = modal.querySelectorAll(".estado-item");
            const todosResueltos = [...equiposEstado].every(e => e.classList.contains("estado-check"));

            const codigo = estadoItem.getAttribute("data-codigo");
            const resumenDiv = document.querySelector(`.log-codigo[data-id="${codigo}"]`)
                ?.closest(".log-item")
                ?.querySelector(".log-estado-resumen");

            if (!resumenDiv) return;

            if (todosResueltos) {
                resumenDiv.classList.remove("anomalia", "normal");
                resumenDiv.classList.add("solucionado");
                resumenDiv.innerHTML = "🚧 Solucionado";
            } else {
                const tieneAnomalia = [...equiposEstado].some(e => e.classList.contains("estado-x"));
                if (tieneAnomalia) {
                    resumenDiv.classList.remove("solucionado", "normal");
                    resumenDiv.classList.add("anomalia");
                    resumenDiv.innerHTML = "⚠️ Anomalía detectada";
                } else {
                    resumenDiv.classList.remove("solucionado", "anomalia");
                    resumenDiv.classList.add("normal");
                    resumenDiv.innerHTML = "✅ Sin anomalías";
                }
            }

            // Recalcular anomalías del OS actual
            const totalActual = document.querySelectorAll(".log-estado-resumen.anomalia").length;
            contadoresAnomalias[currentOS] = totalActual;
            actualizarBadges();

            // =============================
            // 🔸 Llamada backend
            // =============================
            const equipo = estadoItem.getAttribute("data-equipo");
            const endpoint = currentOS === "windows"
                ? "/windows/marcar_resuelto"
                : "/linux/marcar_resuelto";

            fetch(endpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ codigo, equipo })
            })
            .then(r => r.json())
            .then(res => {
                if (res.success) {
                    console.log(`✅ CSV ${currentOS} actualizado:`, res.mensaje);
                } else {
                    console.error(`❌ Error al actualizar CSV ${currentOS}:`, res.error);
                }
            })
            .catch(err => console.error(`⚠️ Error de conexión al marcar resuelto (${currentOS}):`, err));
        });
    });

    modal.querySelector(".close-modal").onclick = () => {
        modal.style.display = "none";
    };
    modal.style.display = "block";
}


// ============================
// 👁️ Modal de Apariciones por Equipo (solo Windows)
// ============================

// ============================
// 👁️ Modal de Apariciones por Equipo (Windows y Linux)
// ============================

async function mostrarApariciones(equipo, codigo) {
    const modal = document.getElementById("modalApariciones");
    const lista = document.getElementById("listaApariciones");
    lista.innerHTML = "<p>Cargando apariciones...</p>";
    modal.style.display = "block";

    // 🔹 Determinar el endpoint automáticamente
    const endpoint = currentOS === "windows"
        ? `/windows/apariciones/${equipo}/${codigo}`
        : `/linux/apariciones/${equipo}/${codigo}`;

    try {
        const res = await fetch(endpoint);
        const data = await res.json();

        if (!Array.isArray(data) || data.length === 0) {
            lista.innerHTML = "<p>No hay apariciones registradas para este equipo.</p>";
            return;
        }

        lista.innerHTML = "";
        data.forEach((aparicion, index) => {
            const div = document.createElement("div");
            div.className = "aparicion-item";
            div.innerHTML = `
                <p><strong>#${index + 1}</strong> — ${aparicion.fecha || "Sin fecha registrada"}</p>
                <button class="btn-ver-detalle" onclick="mostrarDetalleAparicion('${aparicion.id}')">👁️ Ver Detalle</button>
            `;
            lista.appendChild(div);
        });
    } catch (err) {
        lista.innerHTML = `<p class="error-message">Error cargando apariciones: ${err.message}</p>`;
    }

    modal.querySelector(".close-modal").onclick = () => modal.style.display = "none";
}


// ============================
// 📄 Modal de Detalle de Aparición
// ============================

async function mostrarDetalleAparicion(id) {
    const modal = document.getElementById("modalDetalleAparicion");
    const pre = document.getElementById("detalleTexto");
    pre.textContent = "Cargando detalle...";
    modal.style.display = "block";

    try {
        const endpoint = currentOS === "windows"
            ? `/windows/aparicion_detalle/${id}`
            : `/linux/aparicion_detalle/${id}`;
        const res = await fetch(endpoint);

        const data = await res.json();

        pre.textContent = data.detalle || "No se encontró información para esta aparición.";
    } catch (err) {
        pre.textContent = `Error al obtener detalle: ${err.message}`;
    }

    modal.querySelector(".close-modal").onclick = () => modal.style.display = "none";
}



// ============================
// Actualizar badges
// ============================
function actualizarBadges() {
    ["windows", "linux"].forEach(os => {
        const badge = document.getElementById(os + "Badge");
        if (badge) {
            const total = contadoresAnomalias[os] || 0;
            badge.textContent = total > 0 ? total : "";
            badge.style.display = total > 0 ? "inline-block" : "none";
        }
    });
}

// ============================
// Funciones de gráficas (placeholders)
// ============================
async function cargarGraficoPastel() { 
    console.log("Cargando gráfico de pastel para:", currentOS);
    // Implementar según necesites
}

async function cargarGraficoBarras() { 
    console.log("Cargando gráfico de barras para:", currentOS);
    // Implementar según necesites
}

document.getElementById("btnHistorial").addEventListener("click", cargarHistorial);

async function cargarHistorial() {
    const contenedor = document.getElementById("historialContenido");
    const wrapper = document.getElementById("historialContainer");

    wrapper.classList.remove("hidden");
    contenedor.innerHTML = "<div class='loading'>Cargando historial...</div>";

    try {
        const res = await fetch("/historial");
        const data = await res.json();

        if (!Array.isArray(data) || data.length === 0) {
            contenedor.innerHTML = "<p>No hay registros solucionados todavía.</p>";
            return;
        }

        contenedor.innerHTML = "";
        data.forEach(item => {
            const card = document.createElement("div");
            card.className = "card historial-card";
            card.innerHTML = `
                <div class="historial-header">
                    <span class="historial-origen ${item.origen.toLowerCase()}">${item.origen}</span>
                    <span class="historial-fecha">${item.fecha}</span>
                </div>
                <div><strong>Equipo:</strong> ${item.equipo}</div>
                <div><strong>Código:</strong> ${item.codigo}</div>
                <div><strong>Descripción:</strong> ${item.descripcion}</div>
            `;
            contenedor.appendChild(card);
        });
    } catch (err) {
        contenedor.innerHTML = `<p class='error-message'>Error cargando historial: ${err.message}</p>`;
    }
}


// ============================
// 👁️ Modal de Apariciones por Equipo (Linux)
// ============================

async function mostrarAparicionesLinux(equipo, codigo) {
    const modal = document.getElementById("modalApariciones");
    const lista = document.getElementById("listaApariciones");
    lista.innerHTML = "<p>Cargando apariciones...</p>";
    modal.style.display = "block";

    try {
        const res = await fetch(`/linux/apariciones/${equipo}/${codigo}`);
        const data = await res.json();

        if (!Array.isArray(data) || data.length === 0) {
            lista.innerHTML = "<p>No hay apariciones registradas para este equipo.</p>";
            return;
        }

        lista.innerHTML = "";
        data.forEach((aparicion, index) => {
            const div = document.createElement("div");
            div.className = "aparicion-item";
            div.innerHTML = `
                <p><strong>#${index + 1}</strong> — ${aparicion.fecha || "Sin fecha registrada"}</p>
                <button class="btn-ver-detalle" onclick="mostrarDetalleAparicionLinux('${aparicion.id}')">👁️ Ver Detalle</button>
            `;
            lista.appendChild(div);
        });
    } catch (err) {
        lista.innerHTML = `<p class="error-message">Error cargando apariciones Linux: ${err.message}</p>`;
    }

    modal.querySelector(".close-modal").onclick = () => modal.style.display = "none";
}

// ============================
// 📄 Modal de Detalle de Aparición (Linux)
// ============================

async function mostrarDetalleAparicionLinux(id) {
    const modal = document.getElementById("modalDetalleAparicion");
    const pre = document.getElementById("detalleTexto");
    pre.textContent = "Cargando detalle...";
    modal.style.display = "block";

    try {
        const res = await fetch(`/linux/aparicion_detalle/${id}`);
        const data = await res.json();

        pre.textContent = data.detalle || "No se encontró información para esta aparición.";
    } catch (err) {
        pre.textContent = `Error al obtener detalle: ${err.message}`;
    }

    modal.querySelector(".close-modal").onclick = () => modal.style.display = "none";
}


document.getElementById("btnLogout").addEventListener("click", function(e) {
    const confirmar = confirm("¿Seguro que deseas cerrar sesión?");
    if (!confirmar) e.preventDefault();
});



