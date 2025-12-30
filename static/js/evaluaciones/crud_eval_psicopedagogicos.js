$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#Agregaradir").hide();

  let tabla = null; // aqu� guardamos la instancia del DataTable

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const gestion = formData.get("gestion");

    const data = { establecimiento, gestion };

    $("#Agregaradir").show();

    $.ajax({
      type: "POST",
      url: "/listado_eval_psicope",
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
          const claseFila = obtenerClaseEstado(item.estado_psicope);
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
          // si ya existe, actualizar datos
          tabla.clear().rows.add($("#tablaEstudiantes tbody tr")).draw();
        } else {
          // primera vez, inicializamos DataTable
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
      }
    });
  });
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
      $("#formAgregarPsicope").off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);

        const data = {
            id_estudiante: formData.get("id"),
            rut: formData.get("rut"),
            gestion: formData.get("gestion"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            fecha_proceso: formData.get("fecha_proceso"),
            par_reev: formData.get("par_reev"),
            pspd_eval: formData.get("pspd_eval"),
            pspd_tabdea: formData.get("pspd_tabdea"),
            pspd_dea: formData.get("pspd_dea"),
            discrepancias: formData.get("discrepancias"),
            pspd_igc: formData.get("pspd_igc"),
            pspd_igl: formData.get("pspd_igl"),
            pspd_iige: formData.get("pspd_iige"),
            pspd_igm: formData.get("pspd_igm"),
            pspd_iprom: formData.get("pspd_iprom"),
            pspd_criterio: formData.get("pspd_criterio"),
            pse2023a_fi: formData.get("pse2023a_fi"),
            pse2023a_fe: formData.get("pse2023a_fe"),
            pse2023a_fo: formData.get("pse2023a_fo"),
            pse2023a_pap: formData.get("pse2023a_pap"),
            pse2023a_criterio: formData.get("pse2023a_criterio"),
            pse2024b_feb: formData.get("pse2024b_feb"),
            pse2024b_criterio: formData.get("pse2024b_criterio"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            sugerencias: formData.get("sugerencias"),
            predominio_lateralidad: formData.get("predominio_lateralidad"),
            predominio_hemisferio: formData.get("predominio_hemisferio"),
            intereses: formData.get("intereses"),
            conducta: formData.get("conducta"),
            puntaje: formData.get("puntaje"),
            logro: formData.get("logro"),
            puntaje_b: formData.get("puntaje_b"),
            logro_b: formData.get("logro_b"),                         
            estado_psicope: formData.get("estado_psicope"), // Aseguramos que estado_psicope tenga un valor por defecto
            progresos: formData.get("progresos"),
            necapoyo: formData.get("necapoyo")            
    };


        $.ajax({
          type: "POST",
          url: "/evaluaciones/agregar_psicope",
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
      $('#formEditarPsicope').off("submit").on("submit", function (e) {
        e.preventDefault();
        const formData = new FormData(this);
        console.log(formData.get("id"))     
        console.log(formData.get("gestion")) 
        console.log(formData.get("rut_evaluador"))
        console.log(formData.get("fecha_evaluacion"))
        console.log(formData.get("fecha_proceso"))
        console.log(formData.get("par_reev"))
        console.log(formData.get("pspd_eval"))
        console.log(formData.get("pspd_tabdea"))
        console.log(formData.get("pspd_dea"))
        console.log(formData.get("pspd_igc"))
        console.log(formData.get("pspd_igl"))
        console.log(formData.get("pspd_iige"))
        console.log(formData.get("pspd_igm"))
        console.log(formData.get("pspd_iprom"))
        console.log(formData.get("pspd_criterio"))
        console.log(formData.get("pse2023a_fi"))
        console.log(formData.get("pse2023a_fe"))
        console.log(formData.get("pse2023a_fo"))
        console.log(formData.get("pse2023a_pap"))
        console.log(formData.get("pse2023a_criterio"))
        console.log(formData.get("pse2024b_feb"))
        console.log(formData.get("pse2024b_criterio"))
        console.log(formData.get("fortalezas"))
        console.log(formData.get("debilidades"))
        console.log(formData.get("predominio_lateralidad"))
        console.log(formData.get("predominio_hemisferio"))
        
        const data = {
            id_estudiante: formData.get("id"),
            rut: formData.get("rut"),
            gestion: formData.get("gestion"),
            rut_evaluador: formData.get("rut_evaluador"),
            fecha_evaluacion: formData.get("fecha_evaluacion"),
            fecha_proceso: formData.get("fecha_proceso"),
            par_reev: formData.get("par_reev"),
            pspd_eval: formData.get("pspd_eval"),
            pspd_tabdea: formData.get("pspd_tabdea"),
            pspd_dea: formData.get("pspd_dea"),
            discrepancias: formData.get("discrepancias"),
            pspd_igc: formData.get("pspd_igc"),
            pspd_igl: formData.get("pspd_igl"),
            pspd_iige: formData.get("pspd_iige"),
            pspd_igm: formData.get("pspd_igm"),
            pspd_iprom: formData.get("pspd_iprom"),
            pspd_criterio: formData.get("pspd_criterio"),
            pse2023a_fi: formData.get("pse2023a_fi"),
            pse2023a_fe: formData.get("pse2023a_fe"),
            pse2023a_fo: formData.get("pse2023a_fo"),
            pse2023a_pap: formData.get("pse2023a_pap"),
            pse2023a_criterio: formData.get("pse2023a_criterio"),
            pse2024b_feb: formData.get("pse2024b_feb"),
            pse2024b_criterio: formData.get("pse2024b_criterio"),
            fortalezas: formData.get("fortalezas"),
            debilidades: formData.get("debilidades"),
            sugerencias: formData.get("sugerencias"),
            predominio_lateralidad: formData.get("predominio_lateralidad"),
            predominio_hemisferio: formData.get("predominio_hemisferio"),
            intereses: formData.get("intereses"),
            conducta: formData.get("conducta"),
            puntaje: formData.get("puntaje"),
            logro: formData.get("logro"),
            puntaje_b: formData.get("puntaje_b"),
            logro_b: formData.get("logro_b"),             
            estado_psicope: formData.get("estado_psicope"), // Aseguramos que estado_psicope tenga un valor por defecto
            progresos: formData.get("progresos"),
            necapoyo: formData.get("necapoyo")            
    };


        $.ajax({
          type: "POST",
          url: "/evaluaciones/editar_psicope",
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
    cargarModalevaluaciones("/evaluaciones/agregarlo_psicope/" + id, "Agregar evaluaciones");
    $("#modalevaluaciones").modal("hide").on("hidden.bs.modal", function () {
      $("#modalevaluacionesBody").empty();
    });
    $("#modalevaluaciones").hide();
  });

  $(document).on("click", ".btn-ver-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/ver_psicopeda/" + id, "Ver evaluaciones");
  });

  $(document).on("click", ".btn-editar-estudiante", function () {
    const id = $(this).data("id");
    cargarModalevaluaciones("/evaluaciones/editarlo_psicope/" + id, "Editar evaluaciones");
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
