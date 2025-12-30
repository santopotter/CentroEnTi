$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();
  $("#loading").hide();
  $("#tablaEstudiantes").hide();

  $("#form_listantecedentes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const gestion = formData.get("gestion");


    const data = { establecimiento,gestion };


    $.ajax({
      type: "POST",
      url: "/listado_estudiantesante",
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
                    <td>${item.rutdv}</td>
                    <td>${item.fecnacimiento}</td>
                    <td>${item.nacionalidad}</td>
                    <td>
                        <button class="btn btn-primary btn-sm btn-agregar-antecedentes" data-id="${item.id_estudiante}">Agregar</button>
                        <button class="btn btn-info btn-sm btn-ver-antecedentes" data-id="${item.id_estudiante}">Ver</button>
                        <button class="btn btn-warning btn-sm btn-editar-antecedentes" data-id="${item.id_estudiante}">Editar</button>
                        <button class="btn btn-danger btn-sm btn-eliminar-antecedentes" data-id="${item.id_estudiante}">Eliminar</button>
                    </td>
                </tr>`;
          tbody.append(fila);
        });

        // Reiniciar DataTable si ya estaba aplicado
        if ($.fn.DataTable.isDataTable('#tablaEstudiantes')) {
          $('#tablaEstudiantes').DataTable().clear().destroy();
        }

        $('#tablaEstudiantes').DataTable({
          pageLength: 5,
          lengthChange: false,
          language: {
            search: "🔍 Buscar:",
            paginate: {
              previous: "⬅️",
              next: "➡️"
            },
            zeroRecords: "No se encontraron registros.",
            info: "Mostrando _START_ a _END_ de _TOTAL_",
            infoEmpty: "Sin registros"
          }
        });

        $("#tablaEstudiantes").show();
      },
      error: function () {
        $("#loading").hide();
        $("#tablaEstudiantes").hide();
        alert("Error al obtener datos de estudiantes.");
      }
    });
  });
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
          $("#idestablecimiento").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach((item) => {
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
 
    $("#formAgregarAntecedentes").off("submit").on("submit", function (e) {
        e.preventDefault();

        const form = $(this)[0];
        const formData = new FormData(form);
         console.log(formData.get("id"))
          console.log(formData.get("rut"))
        console.log(formData.get("cn"))
        console.log(formData.get("fecautorizacion"))
        console.log(formData.get("fecanamnesis"))
        console.log(formData.get("anamnesis"))
            
        const data = {
          id_estudiante: formData.get("id"),
          rut: formData.get("rut"),
          cn: formData.get("cn"),
          fecautorizacion: formData.get("fecautorizacion"),
          fecanamnesis: formData.get("fecanamnesis"),
          anamnesis: formData.get("anamnesis")
        };

        $.ajax({
          type: "POST",
          url: "/antecedentes/agregarlo", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            alert("El antecedente del Estudiante fue agregado correctamente !!!");
             
            document.activeElement.blur();
             $("#modalEstudiante").modal("hide");
             $("#modalEstudiante").on('hidden.bs.modal', function () {
                  $("#modalEstudianteBody").empty();
                  $("#modalEstudianteLabel").text("");  
                  $(this).off('hidden.bs.modal');
               });
          },
          error: function () {
            alert("Error al agregar estudiante");
          }
        });
      });

    $('#formEditarAntecedentes').submit(function(e) {
          e.preventDefault();

              const form = $(this)[0];
              const formData = new FormData(form);
              console.log(formData.get("id"))
      
              console.log(formData.get("cn"))
              console.log(formData.get("fecautorizacion"))
              console.log(formData.get("fecanamnesis"))
              console.log(formData.get("anamnesis"))
             
              const data = {
                id_estudiante:formData.get("id"),
                cn: formData.get("cn"),
                fecautorizacion: formData.get("fecautorizacion"),
                fecanamnesis: formData.get("fecanamnesis"),
                anamnesis:formData.get("anamnesis"),
              };

              $.ajax({
                type: "POST",
                url: "/antecedentes/editarlo", 
                data: JSON.stringify(data),
                contentType: "application/json",
                success: function (response) {
                  alert(response.actualizado)
                   if (response.actualizado) {
                        alert("✅ Los Antecedentes del estudiantes fue actualizado correctamente !!!");
                    } else {
                        alert("⚠️ No se realizaron cambios (datos iguales o ID no encontrado).");
                    }

                  document.activeElement.blur();
                  $("#modalEstudiante").modal("hide");
                  $("#modalEstudiante").on('hidden.bs.modal', function () {
                        $("#modalEstudianteBody").empty();
                        $("#modalEstudianteLabel").text("");  
                        $(this).off('hidden.bs.modal');
                    });

                },
                error: function () {
                  alert("Error al actualizar estudiante");
                }
              });
        });      
    });

    document.activeElement.blur();
    $("#modalEstudiante").modal("hide");
    $("#modalEstudiante").on('hidden.bs.modal', function () {
        $("#modalEstudianteBody").empty();
        $("#modalEstudianteLabel").text("");  
        $(this).off('hidden.bs.modal');
      });
}

$("#modalEstudiante").modal("hide").on('hidden.bs.modal', function () {

    $("#modalEstudianteBody").empty(); 
    $("#modalEstudianteLabel").text("");  
    $(this).off('hidden.bs.modal');
  });


$(document).on("click", ".btn-agregar-antecedentes", function () {
  const id = $(this).data("id");
 
    $.get("/antecedentes/verifica/" + id, function (respuesta) {
        if (respuesta.existe === false) {
            cargarModalEstudiante("/antecedentes/agregar/" + id, "Agregar Antecedentes");
        } else {
            alert("Ya existen antecedentes para este estudiante.");
        }
    }).fail(function () {
        alert("Error al verificar antecedentes.");
    });
});

// Ver estudiante
$(document).on("click", ".btn-ver-antecedentes", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/antecedentes/ver/" + id, "Datos Antecedentes");
});

// Editar estudiante
$(document).on("click", ".btn-editar-antecedentes", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/antecedentes/editar/" + id, "Editar Antecedentes");
});

// Eliminar estudiante
$(document).on("click", ".btn-eliminar-antecedentes", function () {
  const id = $(this).data("id");
  if (confirm("¿Estás seguro de eliminar estos antecedentes?")) {
    $.post("/antecedentes/eliminar/" + id, function () {
      alert("Antecedentes eliminados.");
      $("#form_listantecedentes").submit(); // Recargar listado
    });
  }
  });

});