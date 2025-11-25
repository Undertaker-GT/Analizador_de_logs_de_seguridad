$(document).ready(function () {
  // Obtener eventos desde Flask API
  $.getJSON("/eventos", function (eventos) {
    console.log("Eventos cargados:", eventos); // Debug en consola

    $("#eventSelect").select2({
      data: eventos,
      placeholder: "Selecciona o busca un evento...",
      width: '400px'
    });
  }).fail(function (jqxhr, textStatus, error) {
    console.error("Error cargando eventos:", textStatus, error);
  });

  // Cuando se presione el botón consultar
  $("#btnConsultar").on("click", function () {
    const seleccion = $("#eventSelect").val();
    if (seleccion) {
      const url = `https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/event.aspx?eventid=${seleccion}`;
      window.open(url, "_blank"); // abre nueva pestaña
    } else {
      alert("Por favor selecciona un evento");
    }
  });


/* --- Apertura/cierre del modal --- */
const bibliotecaBtn   = document.getElementById('btnBibliotecaLinux');
const bibliotecaModal = document.getElementById('bibliotecaLinuxModal');
const closeBiblioteca = document.getElementById('closeBibliotecaLinux');

if (bibliotecaBtn && bibliotecaModal) {
  bibliotecaBtn.addEventListener('click', (e) => {
    e.preventDefault();
    bibliotecaModal.style.display = 'block';
    document.getElementById('priInput')?.focus();
  });
}
closeBiblioteca?.addEventListener('click', () => {
  bibliotecaModal.style.display = 'none';
});
window.addEventListener('click', (e) => {
  if (e.target === bibliotecaModal) bibliotecaModal.style.display = 'none';
});
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') bibliotecaModal.style.display = 'none';
});

/* --- Cálculo PRI → facility + severity --- */
async function calcularPRI(pri) {
  const p = parseInt(pri, 10);
  if (Number.isNaN(p) || p < 0 || p > 191) {
    alert("Introduce un número válido (0–191)");
    return;
  }
  const res = await fetch(`/api/linux/pri/${p}`);
  const data = await res.json();

  const f = data.facility || {};
  const s = data.severity || {};

  document.getElementById('facilityCodigo').textContent =
    `${f.id ?? '—'} - ${f.name ?? 'Desconocido'}`;
  document.getElementById('facilityDesc').textContent = f.desc ?? '—';

  const icon = [0,1,2,4].includes(s.id) ? '⚠️' : ([3,5].includes(s.id) ? '👁️' : '🏳️');
  document.getElementById('severityTitle').textContent = `${icon} Severity`;
  document.getElementById('severityCodigo').textContent =
    `${s.id ?? '—'} - ${s.name ?? 'Desconocido'}`;
  document.getElementById('severityDesc').textContent = s.desc ?? '—';

  document.getElementById('resultadoPRI').style.display = 'block';
}
// Disparar la consulta desde el botón del modal
const btnCalcularPRI = document.getElementById('btnCalcularPRI');
const priInput = document.getElementById('priInput');

if (btnCalcularPRI && priInput) {
  btnCalcularPRI.addEventListener('click', (e) => {
    e.preventDefault(); // por si está dentro de un <form>
    calcularPRI(priInput.value);
  });

  // Permitir Enter en el input
  priInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      calcularPRI(priInput.value);
    }
  });
}



});
