$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();

  $("#loading").hide();
  $("#tablaEstudiantes").hide();

  let tabla = null; // guardamos la instancia de DataTable

  $("#form_listfamilia").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento = formData.get("idestablecimiento");
    var gestion = formData.get("gestion");

    var data = { establecimiento, gestion };

    $.ajax({
      type: "POST",
      url: "/listado_estudiantesfamiliages",
      data: JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#loading").hide();
        $("#tablaEstudiantes").show();

        arregloEstudiantes = data.estudiantes;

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
                <button class="btn btn-primary btn-sm btn-agregar-familia" data-id="${item.id_estudiante}">Agregar</button>
                <button class="btn btn-info btn-sm btn-ver-familia" data-id="${item.id_estudiante}">Ver</button>
                <button class="btn btn-warning btn-sm btn-editar-familia" data-id="${item.id_estudiante}">Editar</button>
                <button class="btn btn-danger btn-sm btn-eliminar-familia" data-id="${item.id_estudiante}">Eliminar</button>
              </td>
            </tr>
          `;
          tbody.append(fila);
        });

        if (tabla) {
          // si ya existe, solo actualizo las filas
          tabla.clear().rows.add($("#tablaEstudiantes tbody tr")).draw();
        } else {
          // primera vez: inicializo el DataTable
          tabla = $('#tablaEstudiantes').DataTable({
            pageLength: 5,
            lengthChange: false,
            language: {
              search: "������ Buscar:",
              paginate: {
                previous: "⬅️",
                next: "➡️"
              },
              zeroRecords: "No se encontraron estudiantes.",
              info: "Mostrando _START_ a _END_ de _TOTAL_",
              infoEmpty: "Sin registros"
            }
          });
        }
      },
      error: function () {
        $("#loading").hide();
        alert("Error al obtener estudiantes.");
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

// Funciones para abrir modales de Ver, Editar, Eliminar y Agregar familia

function cargarModalEstudiante(url, titulo) {
  $("#modalEstudianteLabel").text(titulo);
  $("#modalEstudianteBody").html("<p class='text-center'>Cargando...</p>");
  $("#modalEstudiante").modal("show");

  $.get(url, function (data) {

    $("#modalEstudianteBody").html(data);
      recuperar_pais();  
      // botones del modal agregar (guardar)
    $("#formAgregarFamilia").off("submit").on("submit", function (e) {
        e.preventDefault();

        const form = $(this)[0];
        const formData = new FormData(form);
         console.log(formData.get("id"))
          console.log(formData.get("rut"))
        console.log(formData.get("nomapoderado1"))
        console.log(formData.get("nomapoderado2"))
        console.log(formData.get("participacion"))
        console.log(formData.get("puntuacion"))
         console.log(formData.get("aimportante"))   
         console.log(formData.get("aparental"))     
        const data = {
          id_estudiante: formData.get("id"),
          rut: formData.get("rut"),
          nomapoderado1: formData.get("nomapoderado1"),
          nomapoderado2: formData.get("nomapoderado2"),
          participacion: formData.get("participacion"),
          puntuacion: formData.get("puntuacion"),
          participacion_b: formData.get("participacion_b"),
          puntuacion_b: formData.get("puntuacion_b"),          
          aimportante: formData.get("aimportante"),
          aparental: formData.get("aparental")
        };

        $.ajax({
          type: "POST",
          url: "/familia/agregarlo", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if(response.status=='ok')
             alert("La familia del Estudiante fue agregado correctamente !!!");
             else 
             alert("Error al agregar familia");
            document.activeElement.blur();
             
            document.activeElement.blur();
             $("#modalEstudiante").modal("hide");
             $("#modalEstudiante").on('hidden.bs.modal', function () {
                  $("#modalEstudianteBody").empty();
                  $("#modalEstudianteLabel").text("");  
                  $(this).off('hidden.bs.modal');
               });
          },
          error: function () {
            alert("Error al agregar familia del estudiante ");
          }
        });
      });
      // botones del modal edita (actualiza)
    $('#formEditarFamilia').submit(function(e) {
          e.preventDefault();

              const form = $(this)[0];
              const formData = new FormData(form);
                console.log(formData.get("id"))
                console.log(formData.get("idfam"))
                console.log(formData.get("rut"))
              console.log(formData.get("nomapoderado1"))
              console.log(formData.get("nomapoderado2"))
              console.log(formData.get("participacion"))
              console.log(formData.get("puntuacion"))
              console.log(formData.get("aimportante"))   
              console.log(formData.get("aparental"))    
             
              const data = {
                    id_estudiante: formData.get("id"),
                    id_familia: formData.get("idfam"),
                    nomapoderado1: formData.get("nomapoderado1"),
                    nomapoderado2: formData.get("nomapoderado2"),
                    participacion: formData.get("participacion"),
                    puntuacion: formData.get("puntuacion"),
                    participacion_b: formData.get("participacion_b"),
                    puntuacion_b: formData.get("puntuacion_b"), 
                    aimportante: formData.get("aimportante"),
                    aparental: formData.get("aparental")
              };

              $.ajax({
                type: "POST",
                url: "/familia/editarlo", 
                data: JSON.stringify(data),
                contentType: "application/json",
                success: function (response) {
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
// agrega familia
$(document).on("click", ".btn-agregar-familia", function () {
  const id = $(this).data("id");
      $.get("/familia/verifica/" + id, function (respuesta) {
        if (respuesta.existe === false) {
            cargarModalEstudiante("/familia/agregar/" + id, "Agregar Familia");
        } else {
            alert("Ya existen familia para este estudiante.");
        }
    }).fail(function () {
        alert("Error al verificar familia.");
    });
});

// Ver familoia
$(document).on("click", ".btn-ver-familia", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/familia/ver/" + id, "Datos Familia");
});

// Editar familia
$(document).on("click", ".btn-editar-familia", function () {
  const id = $(this).data("id");
 
    $.get("/familia/verifica/" + id, function (respuesta) {
        if (respuesta.existe === true) {
            cargarModalEstudiante("/familia/editar/" + id, "Editar Familia");
        } else {
            alert("No exista datos de familia para este estudiante tiene que Agregar.");
        }
    }).fail(function () {
        alert("Error al verificar familia.");
    });
});

// Eliminar familia
$(document).on("click", ".btn-eliminar-familia", function () {
  const id = $(this).data("id");
  $.get("/familia/verificaid/" + id, function (respuesta) {
        const idfam=respuesta.id_familia
        if (idfam) {
            if (confirm("¿Estás seguro de eliminar estos familia?")) {
              $.post("/familia/eliminar/" + idfam, function () {
                alert("Datos de familia fueron eliminados.");
                $("#form_listfamilia").submit(); 
              });
            }
          }
        else {
            alert("No existe datos de familia para este estudiante para eliminar.");
        }
    }).fail(function () {
        alert("Error al verificar familia.");
    });

  });
  
});
