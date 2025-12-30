$(document).ready(function () {
  recuperar_establecimiento();

  $("#loading").hide();
  $("#tablaEstudiantes").hide();

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento = formData.get('idestablecimiento');

    var data = { establecimiento: establecimiento };

    $.ajax({
      type: "POST",
      url: "/listado_estudiantesante", // Ajusta si es necesario
      data: JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();

        if (!data.estudiantes || !Array.isArray(data.estudiantes)) {
          alert("⚠️ No se encontraron registros de antecedentes.");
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
              <td>${item.fecautorizacion || ''}</td>
              <td>${item.fecanamnesis || ''}</td>
              <td>${item.anamnesis || ''}</td>
              <td>
                <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
              </td>
            </tr>`;
          tbody.append(fila);
        });

        if ($.fn.dataTable.isDataTable('#tablaEstudiantes')) {
          $('#tablaEstudiantes').DataTable().clear().destroy();
        }

        $('#tablaEstudiantes').DataTable({
          pageLength: 5,
          lengthChange: false,
          language: {
            search: "🔍 Buscar:",
            paginate: { previous: "⬅️", next: "➡️" },
            zeroRecords: "No se encontraron registros.",
            info: "Mostrando _START_ a _END_ de _TOTAL_",
            infoEmpty: "Sin registros"
          }
        });

        $("#tablaEstudiantes").show();
      },
      error: function () {
        $("#loading").hide();
        alert("Error al recuperar antecedentes");
      }
    });
  });
function recuperar_establecimiento()
{
   $.ajax({
      type: "POST",
      url: "/nombre_establecimiento",
      data:  JSON.stringify({}),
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
          $("#idestablecimiento").append(`<option value="">-- Seleccione una opci�n --</option>`);
          lista.forEach((item) => {
            console.log(item)
                   $("#idestablecimiento").append(`<option value="${item.id_establecimiento}">${item.nombre}</option>`);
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

function recuperar_curso()
{
   $.ajax({
      type: "POST",
      url: "/nombre_curso",
      data:  JSON.stringify({}),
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
          lista.forEach((item) => {
               $("#idcurso").append(`<option value="${item.sigla}">${item.sigla}</option>`);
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

function recuperar_pais()
{
   $.ajax({
      type: "POST",
      url: "/nombre_nacionalidad",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").removeClass("d-none"); 
      },
      success: function (data) {
        $("#loading").addClass("d-none");
     
        if (data.status === "ok") {
          const lista = data.nacionalidades;
          $("#idnacionalidad").empty();  
          $("#idnacionalidad").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach((item) => {
            $("#idnacionalidad").append(`<option value="${item.nacionalidad}">${item.nacionalidad}</option>`);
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

// Funciones para abrir modales de Ver, Editar, Eliminar y Agregar Estudiante

function cargarModalEstudiante(url, titulo) {
  $("#modalEstudianteLabel").text(titulo);
  $("#modalEstudianteBody").html("<p class='text-center'>Cargando...</p>");
  $("#modalEstudiante").modal("show");

  $.get(url, function (data) {

    $("#modalEstudianteBody").html(data);
     recuperar_pais();  
 
     $("#formAgregarEstudiante").off("submit").on("submit", function (e) {
     // $("#formAgregarEstudiante").on("submit", function (e) {
        e.preventDefault();

        const form = $(this)[0];
   
        const formData = new FormData(form);
        console.log(formData.get("rut"))
        console.log(formData.get("gestion"))
        console.log(formData.get("cn"))
        console.log(formData.get("anamnesis"))
        
            
        
        const data = {
          rut: formData.get("rut"),
          fecnacimiento: formData.get("gestion"),
          idnacionalidad: formData.get("cn"),
          idnacionalidad: formData.get("anamnesis")

        };

        $.ajax({
          type: "POST",
          url: "/estudiantes/agregar_ant", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            alert("Estudiante agregado correctamente");
           
          },
          error: function () {
            alert("Error al agregar estudiante");
          }
        });
      });
      });
}

// Agregar estudiante
$(document).on("click", "#btnAgregarEstudiante", function () {
//  alert("entra aqui agregar")
  cargarModalEstudiante("/estudiantes/agregar", "Agregar Estudiante");

  $("#modalEstudiante").modal("hide").on('hidden.bs.modal', function () {
  $("#modalEstudianteBody").empty(); 
});
 $("#modalEstudiante").hide();
            //$("#form_listestudiantes").submit();  // Recarga tabla
});

// Ver estudiante
$(document).on("click", ".btn-ver-estudiante", function () {
//  alert("entra aqui ver")
  const id = $(this).data("id");
  cargarModalEstudiante("/estudiantes/ver/" + id, "Ver Estudiante");
});

// Editar estudiante
$(document).on("click", ".btn-editar-estudiante", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/estudiantes/editar/" + id, "Editar Estudiante");
});

// Eliminar estudiante
$(document).on("click", ".btn-eliminar-estudiante", function () {
  const id = $(this).data("id");
  if (confirm("¿Estás seguro de eliminar este estudiante?")) {
    $.post("/estudiantes/eliminar/" + id, function () {
      alert("Estudiante eliminado.");
      $("#form_listestudiantes").submit(); // Recargar listado
    });
  }
});

});