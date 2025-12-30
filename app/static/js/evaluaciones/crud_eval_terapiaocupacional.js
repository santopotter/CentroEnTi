$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_curso();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#Agregaradir").hide();

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const curso = formData.get("idcurso");

    const data = { establecimiento, curso };

    $("#Agregaradir").show();

    $.ajax({
      type: "POST",
      url: "/listado_eval",
      data: JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        if (!data.estudiantes || !Array.isArray(data.estudiantes)) {
          alert("⚠️ No se encontraron registros de estudiantes.");
          $("#tablaEstudiantes").hide();
          return;
        }

        const arregloEstudiantes = data.estudiantes;
        const tbody = $("#tablaEstudiantes tbody");
        tbody.empty();

        arregloEstudiantes.forEach(item => {
          const fila = `
            <tr>
              <td>${item.nombre_completo}</td>
              <td>${item.rut}</td>
              <td>${item.fecnacimiento}</td>
              <td>${item.nacionalidad}</td>
              <td>
                <button class="btn btn-primary btn-sm btn-agregar-estudiante" data-id="${item.id_estudiante}">Agregar</button>                
                <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
                <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_estudiante}">Eliminar</button>
              </td>
            </tr>`;
          tbody.append(fila);
        });

        $("#tablaEstudiantes").show();
      },
      error: function (jqXHR) {
        $("#loading").hide();
        $("#tablaEstudiantes").hide();
        alert(jqXHR.status === 401 ? "Credenciales inválidas" : "Error de red o servidor");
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
          $("#idestablecimiento").empty();
          $("#idestablecimiento").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach(item => {
            $("#idestablecimiento").append(`<option value="${item.id_establecimiento}">${item.nombre}</option>`);
          });
        } else {
          alert("Error al obtener establecimientos: " + data.mensaje);
        }
      },
      error: function () {
        alert("Error al conectar con el servidor (establecimientos)");
      }
    });
  }

  function recuperar_curso() {
    $.ajax({
      type: "POST",
      url: "/nombre_curso",
      data: JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").removeClass("d-none");
      },
      success: function (data) {
        $("#loading").addClass("d-none");

        if (data.status === "ok") {
          const lista = data.sigla;
          $("#idcurso").empty();
          $("#idcurso").append(`<option value="">-- Seleccione una opción --</option>`);
          $("#idcurso").append(`<option value='9999'>Todas</option>`);
          lista.forEach(item => {
            $("#idcurso").append(`<option value="${item.sigla}">${item.sigla}</option>`);
          });
        } else {
          alert("Error al obtener cursos: " + data.mensaje);
        }
      },
      error: function () {
        alert("Error al conectar con el servidor (cursos)");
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
            par_eva_pai_psicomotor: formData.get("par_eva_pai_psicomotor"),
            puntaje: formData.get("puntaje")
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
            par_eva_pai_psicomotor: formData.get("par_eva_pai_psicomotor"),
            puntaje: formData.get("puntaje")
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
