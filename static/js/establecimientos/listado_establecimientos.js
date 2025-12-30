$(document).ready(function () {

  function cargarTabla() {
    $.ajax({
      type: "POST",
      url: "/listado_todosestablecimientos",
      data: JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        const tbody = $("#tablaEstablecimiento tbody");
        tbody.empty();

        const arregloEstablecimientos = data.establecimiento || [];
        arregloEstablecimientos.forEach(item => {
          const fila = `
            <tr>
              <td>${item.id_establecimiento}</td>
              <td>${item.nombre || ""}</td>
              <td>${item.direccion || ""}</td>
              <td>${item.comuna || ""}</td>
              <td>${item.email || ""}</td>
              <td>${item.numcelular || ""}</td>
              <td>${item.representante || ""}</td>
            </tr>`;
          tbody.append(fila);
        });
      },
      error: function (jqXHR) {
        alert(jqXHR.responseJSON?.mensaje || "Error de red o servidor");
        $("#loading").hide();
        $("#tablaEstablecimiento").hide();
      }
    });
  }

  // Cargar al inicio
  cargarTabla();

  // Valor por defecto para feccreacion = ahora (puedes omitirlo y el backend usará NOW())
  function setNowDatetimeLocal(input) {
    const d = new Date();
    const pad = n => (n < 10 ? "0" + n : n);
    const val = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
    $(input).val(val);
  }
  setNowDatetimeLocal("#est_feccreacion");

  // Alta de establecimiento
  $("#formAgregarEstablecimiento").on("submit", function (e) {
    e.preventDefault();

    const payload = {
      nombre: $("#est_nombre").val().trim(),
      direccion: $("#est_direccion").val().trim(),
      comuna: $("#est_comuna").val().trim(),
      rut: $("#est_rut").val().trim(),
      email: $("#est_email").val().trim(),
      numcelular: $("#est_numcelular").val().trim(),
      representante: $("#est_representante").val().trim(),
      feccreacion: $("#est_feccreacion").val(), // puede venir vacío
      rbd: $("#est_rbd").val().trim()
    };

    if (!payload.nombre || !payload.direccion || !payload.comuna) {
      alert("Nombre, Dirección y Comuna son obligatorios.");
      return;
    }

    $.ajax({
      type: "POST",
      url: "/agregar_establecimiento",
      data: JSON.stringify(payload),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      success: function (resp) {
        if (resp.status === "ok") {
          // Insertar la nueva fila arriba
          const item = resp.establecimiento;
          const fila = `
            <tr>
              <td>${item.id_establecimiento}</td>
              <td>${item.nombre || ""}</td>
              <td>${item.direccion || ""}</td>
              <td>${item.comuna || ""}</td>
              <td>${item.email || ""}</td>
              <td>${item.numcelular || ""}</td>
              <td>${item.representante || ""}</td>
            </tr>`;
          $("#tablaEstablecimiento tbody").prepend(fila);

          // Limpiar y cerrar modal
          $("#formAgregarEstablecimiento")[0].reset();
          $("#modalEstablecimiento").modal("hide");
        } else {
          alert(resp.mensaje || "No se pudo guardar el establecimiento.");
        }
      },
      error: function (jqXHR) {
        alert(jqXHR.responseJSON?.mensaje || "Error de red o servidor");
      }
    });
  });

});
