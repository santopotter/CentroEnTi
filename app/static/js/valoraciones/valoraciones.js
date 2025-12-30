$(document).ready(function () {

  recuperar_establecimiento();
 
 
  $("#loading").hide();
 // $("#AgregarEstudiante").hide();
  $("#tablaEstudiantes").hide();


 $("#form_listvaloraciones").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');

    var data = {
      establecimiento: establecimiento
    }
  //  $("#AgregarEstudiante").show();
      $.ajax({
      type: "POST",
      url: "/listado_estudiantesvalo",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#tablaEstudiantes").show();
        $("#loading").hide();
        arregloEstudiantes=data.valoraciones;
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
                        <button class="btn btn-primary btn-sm btn-agregar-valoraciones" data-id="${item.id_estudiante}">Agregar</button>
                        <button class="btn btn-info btn-sm btn-ver-valoraciones" data-id="${item.id_estudiante}">Ver</button>
                        <button class="btn btn-warning btn-sm btn-editar-valoraciones" data-id="${item.id_estudiante}">Editar</button>
                        <button class="btn btn-danger btn-sm btn-eliminar-valoraciones" data-id="${item.id_estudiante}">Eliminar</button>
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
 
      //boton de modal de agregal guardar
    $("#formAgregarValoraciones").off("submit").on("submit", function (e) {
        e.preventDefault();

        const form = $(this)[0];
        const formData = new FormData(form);
                  
        const data = {
          id_estudiante: formData.get("id"),
          rut: formData.get("rut"),
          gestionrev: formData.get("gestionrev"),
          valorvs: formData.get("valorvs"),
          valorvsd: formData.get("valorvsd"),
          valorvsc: formData.get("valorvsc"),
          rutdr:formData.get("rutdr"),
          fecvaloracion:formData.get("fecvaloracion"),
          comorbilidad:formData.get("comorbilidad"),
          farmacos:formData.get("farmacos"),
          oc:formData.get("oc"),
          otrasat:formData.get("otrasat")
        };

        $.ajax({
          type: "POST",
          url: "/valoraciones/agregarlo", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if(response.status=='ok')
              alert("LA valoracionfue agregado correctamente !!!");
            else 
             alert("Error al agregar valoracion");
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
 // boton de modal edutar actualizar
    $('#formEditarValoraciones').submit(function(e) {
          e.preventDefault();

              const form = $(this)[0];
              const formData = new FormData(form);
              console.log(formData.get("id"))
              console.log(formData.get("valorvs"))
              console.log(formData.get("fecvaloracion"))
              console.log(formData.get("gestionrev"))
              console.log(formData.get("comorbilidad"))
              console.log(formData.get("farmacos"))
              console.log(formData.get("oc"))
              console.log(formData.get("otras_atenciones"))
             
              const data = {
                id_estudiante:formData.get("id"),
                gestionrev: formData.get("gestionrev"),
                valorvs: formData.get("valorvs"),
                valorvsd: formData.get("valorvsd"),
                valorvsc: formData.get("valorvsc"),
                rutdr: formData.get("rutdr"),
                fecvaloracion: formData.get("fecvaloracion"),
                comorbilidad: formData.get("comorbilidad"),
                farmacos: formData.get("farmacos"),
                oc: formData.get("oc"),
                otrasat: formData.get("otrasat"),
              };

              $.ajax({
                type: "POST",
                url: "/valoraciones/editarlo", 
                data: JSON.stringify(data),
                contentType: "application/json",
                success: function (response) {
                   if (response.actualizado) {
                        alert("✅ Los valoraciones del estudiantes fue actualizado correctamente !!!");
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

  // agrega valoracion click del boton grilla
$(document).on("click", ".btn-agregar-valoraciones", function () {
  const id = $(this).data("id");
   $.get("/valoraciones/verifica/" + id, function (respuesta) {
        if (respuesta.existe === false) {
             cargarModalEstudiante("/valoraciones/agregar/" + id, "Agregar valoraciones");
       } else {
            alert("Ya existen valoraciones para este estudiante.");
        }
    }).fail(function () {
        alert("Error al verificar valoraciones.");
    });
});

// Ver valoracion
$(document).on("click", ".btn-ver-valoraciones", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/valoraciones/ver/" + id, "Datos valoraciones");
  
});

// Editar valoracion
$(document).on("click", ".btn-editar-valoraciones", function () {
  const id = $(this).data("id");
  
    $.get("/valoraciones/verifica/" + id, function (respuesta) {
        if (respuesta.existe === true) {
           cargarModalEstudiante("/valoraciones/editar/" + id, "Editar valoraciones");
       } else {
            alert("No exista datos de valoraciones para este estudiante tiene que Agregar.");
        }
    }).fail(function () {
        alert("Error al verificar valoraciones.");
    });
});

// Eliminar valoraciones
$(document).on("click", ".btn-eliminar-valoraciones", function () {
  const id = $(this).data("id");
  if (confirm("¿Estás seguro de eliminar estos valoraciones?")) {
    $.post("/valoraciones/eliminar/" + id, function () {
      alert("valoraciones eliminados.");
      $("#form_listvaloraciones").submit(); // Recargar listado
    });
  }
  });

});
