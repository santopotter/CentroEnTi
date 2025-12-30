$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#Agregaradir").hide();

  let tabla = null; // instancia de DataTable

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const gestion = formData.get("gestion");

    const data = { establecimiento, gestion };

    $("#Agregaradir").show();

    $.ajax({
      type: "POST",
      url: "/listado_eval_tocup",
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
          const claseFila = obtenerClaseEstado(item.estado_tocup);
          const fila = `
            <tr class="${claseFila}">
              <td>${item.nombre_completo}</td>
              <td>${item.rutdv}</td>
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
          // Si ya existe, actualizar datos
          tabla.clear().rows.add($("#tablaEstudiantes tbody tr")).draw();
        } else {
          // Primera vez: inicializar DataTable
          tabla = $('#tablaEstudiantes').DataTable({
            pageLength: 5,
            lengthChange: false,
            language: {
              search: "?? Buscar:",
              paginate: {
                previous: "??",
                next: "??"
              },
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
function recuperar_gestion()
{
   $.ajax({
      type: "POST",
      url: "/recuperar_gestion",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").removeClass("d-none"); 
      },
      success: function (data) {
        $("#loading").addClass("d-none");
        if (data.status === "ok") {
          const lista = data.gestion;
          $("#gestion").empty();  
          $("#gestion").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach((item) => {
               $("#gestion").append(`<option value="${item.gestion}">${item.gestion}</option>`);
          });
        } else {
          alert("Error no se obtuvo datos: " + data.mensaje);
        }
      },
      error: function (jqXHR) {
       

        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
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
      $("#formAgregartocup").off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);
          console.log(formData.get("id"));
          console.log(formData.get("rut"));
          console.log(formData.get("gestion"));
          console.log(formData.get("semestre"));
          console.log(formData.get("rut_evaluador"));
          console.log(formData.get("fecha_evaluacion"));
          console.log(formData.get("par_reev"));
          console.log(formData.get("fortalezas"));
          console.log(formData.get("debilidades"));
          console.log(formData.get("par_eva_pai_psicomotor"));
          console.log(formData.get("puntaje"));
        const data = {
            id_estudiante: formData.get("id"),
            rut: formData.get("rut"),
            gestion: formData.get("gestion"),
            semestre: formData.get("semestre"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            par_reev: formData.get("par_reev"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            sugerencias: formData.get("sugerencias"),            
            par_eva_pai_psicomotor: formData.get("par_eva_pai_psicomotor"),
            puntaje: formData.get("puntaje"),
            par_eva_pai_psicomotor_b: formData.get("par_eva_pai_psicomotor_b"),
            puntaje_b: formData.get("puntaje_b"),            
            Perf_senso_n1: formData.get("Perf_senso_n1"),
            Perf_senso_n2: formData.get("Perf_senso_n2"),
            Perf_senso_n3: formData.get("Perf_senso_n3"),
            Perf_senso_n4: formData.get("Perf_senso_n4"),
            Perf_senso_ja1: formData.get("Perf_senso_ja1"),
            Perf_senso_ja2: formData.get("Perf_senso_ja2"),
            Perf_senso_ja3: formData.get("Perf_senso_ja3"),
            Perf_senso_ja4: formData.get("Perf_senso_ja4"),
            estado_tocup: formData.get("estado_tocup") || 0 // Aseguramos que estado_tocup tenga un valor por defecto
    };
        $.ajax({
          type: "POST",
          url: "/evaluaciones/agregar_tocup",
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
      $('#formEditarTocup').off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);
          console.log(formData.get("id"));
          console.log(formData.get("gestion"));
          console.log(formData.get("semestre"));
          console.log(formData.get("rut_evaluador"));
          console.log(formData.get("fecha_evaluacion"));
          console.log(formData.get("par_reev"));
          console.log(formData.get("fortalezas"));
          console.log(formData.get("debilidades"));
          console.log(formData.get("par_eva_pai_psicomotor"));
          console.log(formData.get("puntaje"));

        const data = {
            id_estudiante: formData.get("id"),
            gestion: formData.get("gestion"),
            semestre: formData.get("semestre"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            par_reev: formData.get("par_reev"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            sugerencias: formData.get("sugerencias"),
            par_eva_pai_psicomotor: formData.get("par_eva_pai_psicomotor"),
            puntaje: formData.get("puntaje"),
            par_eva_pai_psicomotor_b: formData.get("par_eva_pai_psicomotor_b"),
            puntaje_b: formData.get("puntaje_b"),             
            Perf_senso_n1: formData.get("Perf_senso_n1"),
            Perf_senso_n2: formData.get("Perf_senso_n2"),
            Perf_senso_n3: formData.get("Perf_senso_n3"),
            Perf_senso_n4: formData.get("Perf_senso_n4"),
            Perf_senso_ja1: formData.get("Perf_senso_ja1"),
            Perf_senso_ja2: formData.get("Perf_senso_ja2"),
            Perf_senso_ja3: formData.get("Perf_senso_ja3"),
            Perf_senso_ja4: formData.get("Perf_senso_ja4"),
            estado_tocup: formData.get("estado_tocup") || 0 // Aseguramos que estado_tocup tenga un valor por defecto
        };

        $.ajax({
          type: "POST",
          url: "/evaluaciones/editar_tocup",
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if (response.actualizado) {
              alert("✅ Valoración actualizada correctamente.");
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
    
    cargarModalevaluaciones("/evaluaciones/agregarlo_tocup/" + id, "Agregar evaluaciones");
    $("#modalevaluaciones").modal("hide").on("hidden.bs.modal", function () {
      $("#modalevaluacionesBody").empty();
    });
    $("#modalevaluaciones").hide();
  });

  $(document).on("click", ".btn-ver-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/ver_tocup/" + id, "Ver evaluaciones");
  });

  $(document).on("click", ".btn-editar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/editarlo_tocup/" + id, "Editar evaluaciones");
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
