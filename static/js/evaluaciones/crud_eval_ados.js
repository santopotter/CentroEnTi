$(document).ready(function () {
  recuperar_establecimiento();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#Agregaradir").hide();

  let tabla = null; // instancia �nica de DataTable

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const curso = formData.get("idcurso");

    const data = { establecimiento, curso };

    $("#Agregaradir").show();

    $.ajax({
      type: "POST",
      url: "/listado_eval_ados1",
      data: JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        if (!data.estudiantes || !Array.isArray(data.estudiantes)) {
          alert("?? No se encontraron registros de estudiantes.");
          $("#tablaEstudiantes").hide();
          return;
        }

        const arregloEstudiantes = data.estudiantes;
        const tbody = $("#tablaEstudiantes tbody");
        tbody.empty();

        arregloEstudiantes.forEach(item => {
          const claseFila = obtenerClaseEstado(item.estado_ados);
          const fila = `
            <tr class="${claseFila}">
              <td>${item.nombre_completo}</td>
              <td>${item.rut}</td>
              <td>${item.fecnacimiento}</td>
              <td>${item.nacionalidad}</td>
              <td>
                <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                <button class="btn btn-primary btn-sm btn-agregar-estudiante" data-id="${item.id_estudiante}">Agregar</button>
                <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
                <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_estudiante}">Eliminar</button>
              </td>
            </tr>`;
          tbody.append(fila);
        });

        if (tabla) {
          // Si ya existe, actualiza los datos
          tabla.clear().rows.add($("#tablaEstudiantes tbody tr")).draw();
        } else {
          // Primera vez: inicializar DataTable
          tabla = $('#tablaEstudiantes').DataTable({
            pageLength: 5,
            lengthChange: false,
            language: {
              search: "?? Buscar:",
              paginate: { previous: "??", next: "??" },
              zeroRecords: "No se encontraron estudiantes.",
              info: "Mostrando _START_ a _END_ de _TOTAL_",
              infoEmpty: "Sin registros"
            }
          });
        }

        $("#tablaEstudiantes").show();
      },
      error: function () {
        $("#loading").hide();
        alert("Error al obtener estudiantes.");
      }
    });
  });
  function obtenerClaseEstado(valor) {
  if (valor === null || valor === undefined) {
    return ""; // sin clase (blanco)
  }

  switch (parseInt(valor)) {
    case 0:
      return "table-danger";   // rojo
    case 1:
      return "table-warning";  // amarillo
    case 2:
      return "table-success";  // verde
    default:
      return "";
  }
}
function recuperar_establecimiento() {
  $.ajax({
    type: "POST",
    url: "/nombre_establecimiento",
    data: JSON.stringify({}),
    contentType: "application/json; charset=UTF-8",
    dataType: "json",
    beforeSend: function () {
      $("#loading").removeClass("d-none");
    },
    success: function (data) {
      $("#loading").addClass("d-none");

      if (data.status === "ok") {
        const lista = data.establecimiento;
        $("#idestablecimiento").empty(); // vaciamos el select

        // ?? solo mostrar el establecimiento del usuario
        if (userEstablecimientoId && parseInt(userEstablecimientoId) > 0) {
          const item = lista.find(e => e.id_establecimiento == userEstablecimientoId);
          if (item) {
            $("#idestablecimiento").append(
              `<option value="${item.id_establecimiento}">${item.nombre}</option>`
            );
          }
        } else {
          // si es admin u otro rol que puede elegir, mostramos todos
          $("#idestablecimiento").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach(item => {
            $("#idestablecimiento").append(
              `<option value="${item.id_establecimiento}">${item.nombre}</option>`
            );
          });
        }

      } else {
        alert("Error al obtener establecimientos: " + data.mensaje);
      }
    },
    error: function () {
      alert("Error al conectar con el servidor (establecimientos)");
    }
  });
}
  function cargarModalevaluaciones(url, titulo) {
    $("#modalEstudianteLabel").text(titulo);
    $("#modalEstudianteBody").html("<p class='text-center'>Cargando...</p>");
    $("#modalEstudiante").modal("show");

    $.get(url, function (data) {
      $("#modalEstudianteBody").html(data);

      // Agregar evaluación
      $("#formAgregarados").off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);
        console.log(formData.get("id"))
        console.log(formData.get("rut"))
        console.log(formData.get("gestion"))
        console.log(formData.get("semestre"))
        console.log(formData.get("rut_evaluador"))
        console.log(formData.get("fecha_evaluacion"))
        console.log(formData.get("resultado"))
        console.log(formData.get("observacion"))
        console.log(formData.get("analisis"))
        console.log(formData.get("conclusion"))

        const data = {
          id_estudiante: formData.get("id"),
          rut: formData.get("rut"),
          gestion: formData.get("gestion"),
          semestre: formData.get("semestre"),
          rut_evaluador: formData.get("rut_evaluador"),
          fecha_evaluacion: formData.get("fecha_evaluacion"),
          resultado: formData.get("resultado"),
          observacion: formData.get("observacion"),
          analisis: formData.get("analisis"),
          conclusion: formData.get("conclusion"),
          estado_ados: formData.get("estado_ados"),
          afesoc_com: formData.get("afesoc_com"),
          afecsoc_inter: formData.get("afecsoc_inter"),
          compor_res: formData.get("compor_res"),
          punt_glob: formData.get("punt_glob"),
          edad_crono: formData.get("edad_crono"),
        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/agregar_ados",
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function () {
            alert("✅ Estudiante agregado correctamente.");
            cerrarModal();
          },
          error: function () {
            alert("❌ Error al agregar estudiante");
          }
        });
      });

      // Editar evaluación
      $('#formEditarAdos').off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);

        const data = {
          id_estudiante: formData.get("id"),
          gestion: formData.get("gestion"),
          semestre: formData.get("semestre"),
          rut_evaluador: formData.get("rut_evaluador"),
          fecha_evaluacion: formData.get("fecha_evaluacion"),
          resultado: formData.get("resultado"),
          observacion: formData.get("observacion"),
          analisis: formData.get("analisis"),
          conclusion: formData.get("conclusion"),
          estado_ados: formData.get("estado_ados"),
          afesoc_com: formData.get("afesoc_com"),
          afecsoc_inter: formData.get("afecsoc_inter"),
          compor_res: formData.get("compor_res"),
          punt_glob: formData.get("punt_glob"),
          edad_crono: formData.get("edad_crono"),
        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/editar_ados",
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if (response.actualizado) {
              alert("✅ Evaluaci�n actualizada correctamente.");
            } else {
              alert("⚠️ No se realizaron cambios.");
            }
            cerrarModal();
          },
          error: function () {
            alert("❌ Error al actualizar estudiante");
          }
        });
      });
    });
  }

  function cerrarModal() {
    document.activeElement.blur();
    $("#modalEstudiante").modal("hide");
    $("#modalEstudiante").on("hidden.bs.modal", function () {
      $("#modalEstudianteBody").empty();
      $("#modalEstudianteLabel").text("");
      $(this).off("hidden.bs.modal");
    });
  }

  $(document).on("click", ".btn-agregar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/agregarlo_ados/" + id, "Agregar evaluaciones");
    $("#modalevaluaciones").modal("hide").on("hidden.bs.modal", function () {
      $("#modalevaluacionesBody").empty();
    });
    $("#modalevaluaciones").hide();
  });

  $(document).on("click", ".btn-ver-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/ver_ados/" + id, "Ver evaluaciones");
  });

  $(document).on("click", ".btn-editar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/editarlo_ados/" + id, "Editar evaluaciones");
  });

  $(document).on("click", ".btn-eliminar-estudiante", function () {
    const id = $(this).data("id");
    if (confirm("¿Estás seguro de eliminar esta evaluación?")) {
      $.post("/evaluacioness/eliminar/" + id, function () {
        alert("🗑️ Evaluación eliminada.");
        $("#form_listantecedentes").submit();
      });
    }
  });
});
