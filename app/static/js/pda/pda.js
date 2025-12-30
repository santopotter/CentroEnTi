$(document).ready(function () {

  recuperar_establecimiento();
 
 
  $("#loading").hide();
 // $("#AgregarEstudiante").hide();
  $("#tablaEstudiantes").hide();


 $("#form_listpda").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');

    var data = {
      establecimiento: establecimiento
    }
  //  $("#AgregarEstudiante").show();
      $.ajax({
      type: "POST",
      url: "/listado_estudiantespda",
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
                        <button class="btn btn-primary btn-sm btn-agregar-pda" data-id="${item.id_estudiante}">Agregar</button>
                        <button class="btn btn-info btn-sm btn-ver-pda" data-id="${item.id_estudiante}">Ver</button>
                        <button class="btn btn-warning btn-sm btn-editar-pda" data-id="${item.id_estudiante}">Editar</button>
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
    $("#formAgregarPda").off("submit").on("submit", function (e) {
        e.preventDefault();

        const form = $(this)[0];
        const formData = new FormData(form);
                  
        const data = {
          id_estudiante: formData.get("id"),
          gestion: formData.get("gestion"),
          semestre: formData.get("semestre"),
          profesor_jefe: formData.get("profesor_jefe"),
          profesion1: formData.get("profesion1"),
          asistente_aula: formData.get("asistente_aula"),
          profesion2: formData.get("profesion2"),
          horario_aula: formData.get("horario_aula"),
          horario_recursos: formData.get("horario_recursos"),
          tipo_apoyo: formData.get("tipo_apoyo"),
          psicologo: formData.get("psicologo"),
          horariopsi: formData.get("horariopsi"),
          tipo_apoyo_psi: formData.get("tipo_apoyo_psi"),
          fonoaudiologo: formData.get("fonoaudiologo"),
          horariofono: formData.get("horariofono"),
          tipo_apoyo_fono: formData.get("tipo_apoyo_fono"),
          tocupacional: formData.get("tocupacional"),
          horariotocup: formData.get("horariotocup"),
          tipo_apoyo_tocup: formData.get("tipo_apoyo_tocup"),
          pre_informacion: formData.get("pre_informacion"),
          forma_respuesta: formData.get("forma_respuesta"),
          entorno: formData.get("entorno"),
          org_th: formData.get("org_th"),
          grad_niv_comp: formData.get("grad_niv_comp"),
          prio_obj: formData.get("prio_obj"),
          temporalizacion: formData.get("temporalizacion"),
          enriquecimiento: formData.get("enriquecimiento"),
          eliminacion: formData.get("eliminacion")
        };

        $.ajax({
          type: "POST",
          url: "/pda/agregarlo", 
          data: JSON.stringify(data),
          contentType: "application/json",
          success: function (response) {
            if(response.status=='ok')
              alert("El plan de apoyo se ha agregado correctamente !!!");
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
    $('#formEditarPda').submit(function(e) {
          e.preventDefault();

              const form = $(this)[0];
              const formData = new FormData(form);
              console.log(formData.get("id"))
              console.log(formData.get("gestion"))
              console.log(formData.get("semestre"))
              console.log(formData.get("profesor_jefe"))
              console.log(formData.get("profesion1"))
              console.log(formData.get("asistente_aula"))
              console.log(formData.get("profesion2"))
              console.log(formData.get("horario_aula"))
              console.log(formData.get("horario_recursos"))
              console.log(formData.get("tipo_apoyo"))
              console.log(formData.get("psicologo"))
              console.log(formData.get("horariopsi"))
              console.log(formData.get("tipo_apoyo_psi"))
              console.log(formData.get("fonoaudiologo"))
              console.log(formData.get("horariofono"))
              console.log(formData.get("tipo_apoyo_fono"))
              console.log(formData.get("tocupacional"))
              console.log(formData.get("horariotocup"))
              console.log(formData.get("tipo_apoyo_tocup"))
              console.log(formData.get("pre_informacion"))
              console.log(formData.get("forma_respuesta"))
              console.log(formData.get("entorno"))
              console.log(formData.get("org_th"))
              console.log(formData.get("grad_niv_comp"))
              console.log(formData.get("prio_obj"))
              console.log(formData.get("temporalizacion"))
              console.log(formData.get("enriquecimiento"))
              console.log(formData.get("eliminacion"))

             
              const data = {
                id_estudiante:formData.get("id"),
                gestion: formData.get("gestion"),
                semestre: formData.get("semestre"),
                profesor_jefe: formData.get("profesor_jefe"),
                profesion1: formData.get("profesion1"),
                asistente_aula: formData.get("asistente_aula"),
                profesion2: formData.get("profesion2"),
                horario_aula: formData.get("horario_aula"),
                horario_recursos: formData.get("horario_recursos"),
                tipo_apoyo: formData.get("tipo_apoyo"),
                psicologo: formData.get("psicologo"),
                horariopsi: formData.get("horariopsi"),
                tipo_apoyo_psi: formData.get("tipo_apoyo_psi"),
                fonoaudiologo: formData.get("fonoaudiologo"),
                horariofono: formData.get("horariofono"),
                tipo_apoyo_fono: formData.get("tipo_apoyo_fono"),
                tocupacional: formData.get("tocupacional"),
                horariotocup: formData.get("horariotocup"),
                tipo_apoyo_tocup: formData.get("tipo_apoyo_tocup"),
                pre_informacion: formData.get("pre_informacion"),
                forma_respuesta: formData.get("forma_respuesta"),
                entorno: formData.get("entorno"),
                org_th: formData.get("org_th"),
                grad_niv_comp: formData.get("grad_niv_comp"),
                prio_obj: formData.get("prio_obj"),
                temporalizacion: formData.get("temporalizacion"),
                enriquecimiento: formData.get("enriquecimiento"),
                eliminacion: formData.get("eliminacion")
              };

              $.ajax({
                type: "POST",
                url: "/pda/editarlo", 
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
$(document).on("click", ".btn-agregar-pda", function () {
  const id = $(this).data("id");
   $.get("/pda/verifica/" + id, function (respuesta) {
        if (respuesta.existe === false) {
             cargarModalEstudiante("/pda/agregar/" + id, "Agregar valoraciones");
       } else {
            alert("Ya existen plan de apoyo para este estudiante.");
        }
    }).fail(function () {
        alert("Error al verificar Plan de Apoyo.");
    });
});

// Ver valoracion
$(document).on("click", ".btn-ver-pda", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/pda/ver/" + id, "Datos Plan de Apoyo");
  
});

// Editar valoracion
$(document).on("click", ".btn-editar-pda", function () {
  const id = $(this).data("id");
  
    $.get("/pda/verifica/" + id, function (respuesta) {
        if (respuesta.existe === true) {
           cargarModalEstudiante("/pda/editar/" + id, "Editar Plan de Apoyo");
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
    $.post("/pda/eliminar/" + id, function () {
      alert("valoraciones eliminados.");
      $("#form_listpda").submit(); // Recargar listado
    });
  }
  });

});
