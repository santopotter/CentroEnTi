$(document).ready(function () {
  recuperar_establecimiento();
  recuperar_gestion();

  $("#loading").hide();
  $("#miTabla").hide();
  $("#AgregarEstudiante").hide();

  $("#form_listestudiantes").on("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(document.querySelector("form"));
    const establecimiento = formData.get("idestablecimiento");
    const gestion = formData.get("gestion");

    const data = { establecimiento, gestion };

    $("#AgregarEstudiante").show();
      console.log("Datos enviados:", data);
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

  if (!data.estudiantes || !Array.isArray(data.estudiantes)) {
    alert("?? No se encontraron registros.");
    $("#tablaEstudiantes").hide();
    return;
  }

  // ?? Reinicia DataTable ANTES de manipular tbody
  if ($.fn.DataTable.isDataTable('#tablaEstudiantes')) {
    $('#tablaEstudiantes').DataTable().clear().destroy();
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
                  <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                  <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
                  <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_estudiante}">Eliminar</button>
              </td>
          </tr>
      `;
    tbody.append(fila);
  });

  // Inicializas DataTable DESPU�S de llenar
  $('#tablaEstudiantes').DataTable({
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

  $("#tablaEstudiantes").show();
},

      error: function () {
        $("#loading").hide();
        alert("Error al obtener estudiantes.");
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
        e.preventDefault();

        const form = $(this)[0];
        const formData = new FormData(form);
        console.log(formData.get("nombre_completo"))
        console.log(formData.get("rut"))
        console.log(formData.get("fecnacimiento"))
        console.log(formData.get("idnacionalidad"))
        console.log(formData.get("junaebswitch"))

        console.log(formData.get("apoderado1"))
        console.log(formData.get("apoderado2"))
        console.log(formData.get("participacion"))
        console.log(formData.get("puntuacion"))
        console.log(formData.get("aimportante"))
        console.log(formData.get("aparental"))
        let junaeb = 0
        if( formData.get("junaebswitch") == "on" ){
          junaeb = 1;
        }
            
        const data = {
          nombrecompleto: formData.get("nombre_completo"),
          nombresc: formData.get("nombre"),
          rut: formData.get("rut"),
          edad: formData.get("edad"),        
          fecnacimiento: formData.get("fecnacimiento"),
          idnacionalidad: formData.get("idnacionalidad"),
          junaebswitch: junaeb,
          nee: formData.get("nee"),
          nee2022: formData.get("nee2022"),
          nee2021: formData.get("nee2021"),
          nee2020: formData.get("nee2020"),
          nee2019: formData.get("nee2019"),
          nee2018: formData.get("nee2018"),                    
          repitencia: formData.get("repitencia"),
          apoderado1:formData.get("apoderado1"),
          apoderado2:formData.get("apoderado2"),
          participacion:formData.get("participacion"),
          puntuacion:formData.get("puntuacion"),
          participacion_b:formData.get("participacion_b"),
          puntuacion_b:formData.get("puntuacion_b"),          
          aimportante:formData.get("aimportante"),
          aparental:formData.get("aparental")
        };

        $.ajax({
          type: "POST",
          url: "/estudiantes/agregar", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            alert("El Estudiante fue agregado correctamente !!!");
             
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

    $('#formEditarEstudiante').submit(function(e) {
          e.preventDefault();

              const form = $(this)[0];
              const formData = new FormData(form);
              console.log(formData.get("id"))
              console.log(formData.get("nombre_completo"))
              console.log(formData.get("rut"))
              console.log(formData.get("fecnacimiento"))
              console.log(formData.get("nacionalidad"))
              const junaebChecked = $("#junaebswitch").prop("checked") ? 1 : 0;
              console.log("junaeb:", junaebChecked);

              const data = {
                id_estudiante:formData.get("id"),
                nombrecompleto: formData.get("nombre_completo"),
                nombresc: formData.get("nombre"),
                edad: formData.get("edad"),
                rut: formData.get("rut"),
                fecnacimiento: formData.get("fecnacimiento"),
                junaebswitch: junaebChecked,
                nee: formData.get("nee"),
                nee2022: formData.get("nee2022"),
                nee2021: formData.get("nee2021"),
                nee2020: formData.get("nee2020"),
                nee2019: formData.get("nee2019"),
                nee2018: formData.get("nee2018"),
                nee_proyeccion: formData.get("nee_proyeccion"),                
                repitencia: formData.get("repitencia")
              };

              $.ajax({
                type: "POST",
                url: "/estudiantes/editarlo", 
                data: JSON.stringify(data),
                contentType: "application/json",
                success: function (response) {
                   if (response.actualizado) {
                        alert("✅ El Estudiante fue actualizado correctamente !!!");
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

// Agregar estudiante
$(document).on("click", "#btnAgregarEstudiante", function () {
  cargarModalEstudiante("/estudiantes/agregar", "Agregar Estudiante");
});

// Ver estudiante
$(document).on("click", ".btn-ver-estudiante", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/estudiantes/ver/" + id, "Datos Estudiante");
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