$(document).ready(function () {

  recuperar_establecimiento();
  recuperar_curso();
 
  $("#loading").hide();
  $("#AgregarEstudiante").hide();
  $("#tablaEstudiantes").hide();


 $("#form_listestudiantes").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');
    var curso = formData.get('idcurso');
    var data = {
      establecimiento: establecimiento,
      curso: curso
    }
    $("#AgregarEstudiante").show();
      $.ajax({
      type: "POST",
      url: "/listado_estudiantespost",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#tablaEstudiantes").show();
        $("#loading").hide();
        arregloEstudiantes=data.estudiantes;
        let mensaje = "Estudiantes:\n\n";
        arregloEstudiantes.forEach(item => {
            mensaje += `Nombre: ${item.nombre_completo}\n`;
            mensaje += `RUT: ${item.rut}\n`;
            mensaje += `Fecha Nacimiento: ${item.fecnacimiento}\n`;
            mensaje += `Nacionalidad: ${item.nacionalidad}\n\n`;
             });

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
                        <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_estudiante}">Ver</button>
                        <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_estudiante}">Editar</button>
                        <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_estudiante}">Eliminar</button>
                    </td>
                </tr>
            `;
           
            tbody.append(fila);
        });
        
      },
       error: function (jqXHR) {
        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
        $("#loading").hide();
        $("#tablaEstudiantes").hide();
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
          rut: formData.get("rut"),
          fecnacimiento: formData.get("fecnacimiento"),
          idnacionalidad: formData.get("idnacionalidad"),
          junaebswitch: junaeb,

          apoderado1:formData.get("apoderado1"),
          apoderado2:formData.get("apoderado2"),
          participacion:formData.get("participacion"),
          puntuacion:formData.get("puntuacion"),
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
                rut: formData.get("rut"),
                fecnacimiento: formData.get("fecnacimiento"),
                junaebswitch: junaebChecked,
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