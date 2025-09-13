// Validación del formulario
document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("registroForm");
  if (form) {
    form.addEventListener("submit", function (e) {
      const nombre = document.getElementById("nombre").value.trim();
      const email = document.getElementById("email").value.trim();
      const telefono = document.getElementById("telefono").value.trim();
      const categoria = document.getElementById("categoria").value;

      if (nombre === "" || email === "" || telefono === "" || categoria === "") {
        e.preventDefault();
        alert("Por favor completa todos los campos.");
      }
    });
  }

  // Modal en página de pago
  const btnPagar = document.getElementById("btnPagar");
  const modal = document.getElementById("modal");
  const span = document.getElementsByClassName("close")[0];

  if (btnPagar) {
    btnPagar.onclick = function () {
      modal.style.display = "block";
    };
  }

  if (span) {
    span.onclick = function () {
      modal.style.display = "none";
    };
  }

  window.onclick = function (event) {
    if (event.target === modal) {
      modal.style.display = "none";
    }
  };
});