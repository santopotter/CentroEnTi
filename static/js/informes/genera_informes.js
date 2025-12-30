$(document).ready(function () {

  recuperar_establecimiento();

  $("#loading").hide();
  $("#divDatosadicionales").hide();
  $("#tablaEstudiantes").hide();
  
    $("#idestablecimiento").on("change", function () {
  const id = $(this).val();
  if (id) {
    recuperar_curso(id);
  } else {
    // Limpiar select de cursos si se borra la selección
    $("#idcurso").empty();
    $("#idcurso").append(`<option value="">-- Seleccione una opción --</option>`);
  }
});

 $("#form_generainformes").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');
    var curso = formData.get('idcurso');
    var gestion =  formData.get('gestion');
    var semestre =  formData.get('idsemestre');
    var codigoplantilla =  formData.get('idinforme');

    var data = {
      establecimiento: establecimiento,
      curso: curso,
      gestion : gestion,
      semestre : semestre,
      codigoplantilla : codigoplantilla
    }

      $.ajax({
      type: "POST",
      url: "/listado_informes",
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

        const tbody = $("#tablaEstudiantes tbody");
        tbody.empty(); 
        let fechaFormateada 

        arregloEstudiantes.forEach(item => {
          let fec = new Date(item.fecnacimiento);
          fechaFormateada = fec.toLocaleDateString('es-CL');  // o 'es-ES'
            const fila = `
                <tr>
                    <td>${item.nombre_completo}</td>
                    <td>${item.rutdv}</td>
                    <td>${fechaFormateada}</td>
                    <td>${item.nacionalidad}</td>
                    <td>
               
                       ${ item.id_informe === null ? `
                            <button class="btn btn-primary btn-sm btn-generar-informe" data-id="${item.id_estudiante}">
                                <i class="fas fa-file-alt"></i> Generar Informe
                            </button> `
                            : `
                            <button class="btn btn-info btn-sm btn-ver-informe" data-id="${item.id_estudiante}">
                                <i class="fas fa-eye"></i> Ver Informe
                            </button>
                            <span class="text-success ms-2">
                                <i class="fas fa-check-circle"></i> Informe generado
                            </span>
                            `
                          }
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
      
      },
    
    });
  });

  
$(document).on("click", ".btn-generar-informe", function () {

  const idestudiante = $(this).data('id');
  var formData = new FormData(document.getElementById("form_generainformes"));
    var idestablecimiento= formData.get('idestablecimiento');
    const nombre_establecimiento = $("#idestablecimiento option:selected").text();
    var curso = formData.get('idcurso');
    var informe = formData.get('idinforme');
    var semestre =  formData.get('idsemestre');
    var informetext= $("#idinforme option:selected").text();
  
    var data={}
    if (informe =='INF1' && informetext=='Plan de Apoyo'){
        var fecha_articulacion = formData.get('fecha_articulacion');
        var fecha_ajuste = formData.get('fecha_ajuste');
        var fecha_analisis = formData.get('fecha_analisis');
        var fecha_duracion = formData.get('fecha_duracion');
        data = {
            codigoinforme: informe,
            nombre_informe:informetext,
            establecimiento: idestablecimiento,
            nombre_establecimiento:nombre_establecimiento,
            curso:curso,
            semestre:semestre,
            id_estudiante:idestudiante,
            fecha_articulacion:fecha_articulacion,
            fecha_ajuste:fecha_ajuste,
            fecha_analisis:fecha_analisis,
            fecha_duracion:fecha_duracion
          }
    }
    else{
      data = {
           codigoinforme: informe,
            nombre_informe:informetext,
            establecimiento: idestablecimiento,
            nombre_establecimiento:nombre_establecimiento,
            semestre:semestre,
            curso:curso,
            id_estudiante:idestudiante
          }
    }
    
    $.ajax({
            type: "POST",
            url: "/genera_informe",
            data:  JSON.stringify(data),
            contentType: "application/json; charset=UTF-8",
            dataType: "json",
        beforeSend: function () {
            $("#loading").show(); 
            },
        success: function (data) {
          
            if (data.ruta) {
                let ruta_pdf = data.ruta;
                let ruta_docx = ruta_pdf.replace(".pdf", ".docx");
                console.log("fecha_articulacion:", formData.get("fecha_articulacion"));
                console.log("fecha_ajuste:", formData.get("fecha_ajuste"));
                console.log("fecha_analisis:", formData.get("fecha_analisis"));
                console.log("fecha_duracion:", formData.get("fecha_duracion"));
                $('#iframePDF').attr('src', ruta_pdf);
                $('#btnDescargarPDF').attr('href', ruta_pdf).attr('download', '');
                $('#btnDescargarWord').attr('href', ruta_docx).attr('download', '');
                $('#modalPDF').modal('show');
            } else {
                alert("No se pudo generar el informe.");
            }
        },
        error: function () {
            alert("Error al generar el informe.");
        }
    });


    
});

//no es valido
 $("#form_generainformesindividuales").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var idestablecimiento= formData.get('idestablecimiento');
    const nombre_establecimiento = $("#idestablecimiento option:selected").text();
    var informe = formData.get('idinforme');

  
    var data={}
  
    var data = {
      codigoinforme: informe,
      establecimiento: idestablecimiento,
      nombre_establecimiento:nombre_establecimiento,
      nombreestudiante:'David Lazcano',
      rutdv:'4563289-5',
      curso:'2A',
      fecha_articulacion:'Marzo 2025',
      fecha_ajuste:'Abril 2025',
      fecha_analisis:'Agosto 2025',
      fecha_duracion:'Diciembre 2025',
    }

      $.ajax({
      type: "POST",
      url: "/genera_informe",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        if (data.ruta) {
                  $("#iframeInforme").attr("src", data.ruta);
                $("#visorInforme").show();
            } else {
                alert("No se pudo generar el informe");
            }
      },
       error: function (jqXHR) {
        if (jqXHR.status === 401) {
          alert("Credenciales inválidas");
        } else {
          alert("Error de red o servidor");
        }
        $("#loading").hide();
      }
    
    });
  });
//no es valido
  $("#cerrarVisor").click(function () {
        // Oculta el visor
        $("#visorInforme").hide();
        
        // Limpia el contenido del iframe
        $("#iframeInforme").attr("src", "");

        // (Opcional) Restablecer el formulario
        $("#form_generainformes")[0].reset();
    });


$("#selcurso").on("change", function () {
   $("#divDatosadicionales").hide();
   var formData = new FormData(document.getElementById("form_generainformes"));
   var establecimiento = formData.get('idestablecimiento');
   var gestion = new Date().getFullYear();

    if (establecimiento == "") {
      $.notify({
        icon: 'fa fa-times-circle',
        message: "Debe seleccionar un establecimiento."
      }, {
        type: 'warning'
      });
    }
    else {
       $.ajax({
      type: "POST",
      url: "/lista_informes",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      data: JSON.stringify({
          establecimiento: establecimiento      
        }),
      beforeSend: function () {
       $("#loading").removeClass("d-none"); 
      },
      success: function (data) {

        $("#loading").addClass("d-none");
        if (data.status === "ok") {
      
          const lista = data.informes;
          $("#idinforme").empty();  
          $("#idinforme").append(`<option value="">-- Seleccione una opción --</option>`);
          lista.forEach((item) => {
               $("#idinforme").append(`<option value="${item.codigo}">${item.nombre_informe}</option>`);
          });
           $("#gestion").val(gestion);  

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
  
});

$("#selsemestre").on("change", function () {

   var formData = new FormData(document.getElementById("form_generainformes"));
   var establecimiento = formData.get('idestablecimiento');
   var curso = formData.get('idcurso');  
   var nombre_informe = $("#idinforme option:selected").text();
   var informe = formData.get('idinforme');  
   //alert(informe)
    // alert(nombre_informe)
    if (establecimiento == "" || curso=="") {
      $.notify({
        icon: 'fa fa-times-circle',
        message: "Debe seleccionar un establecimiento."
      }, {
        type: 'warning'
      });
    }
    else {
        if(nombre_informe=='Plan de Apoyo')
        {
        $("#divDatosadicionales").show();
        } 
        else { $("#divDatosadicionales").hide();}
    }
  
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
            console.log(item)
                   $("#idestablecimiento").append(`<option value="${item.id_establecimiento}">${item.nombre}</option>`);
          });
        } else {
          alert("Error no se obtuvo datos: " + data.mensaje);
        }
      },
      error: function (jqXHR) {
        if (jqXHR.status === 401) {
          alert("Credenciales invÃ¡lidas");
        } else {
          alert("Error de red o servidor");
        }
      }
    });
}

function recuperar_curso(id_establecimiento)
{
   $.ajax({
      type: "POST",
      url: "/nombre_curso",
      data:  JSON.stringify({ id_establecimiento: id_establecimiento }),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
         $("#loading").removeClass("d-none"); 
      },
      success: function (data) {
         $("#loading").addClass("d-none");
         $("#idcurso").empty();  
         $("#idcurso").append(`<option value="">-- Seleccione una opción --</option>`);
         
         if (data.status === "ok") {
            const lista = data.cursos;
            lista.forEach((item) => {
               $("#idcurso").append(`<option value="${item.sigla}">${item.sigla}</option>`);
            });
         } else {
            alert("Error no se obtuvo cursos: " + data.mensaje);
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







});
