$(document).ready(function () {

  recuperar_establecimiento();
  recuperar_curso();
  $("#loading").hide();
  $("#miTabla").hide();


 $("#form_listpsicologico").on("submit", async function (e) {
    e.preventDefault();


    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');

    var curso = formData.get('idcurso');

    var data = {
      establecimiento: establecimiento,
      curso: curso
    }

      $.ajax({
      type: "POST",
      url: "/listado_eval_psicologicos",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
         $("#miTabla").show();
        $("#loading").hide();
        arreglopsico=data.psico;
        let mensaje = "ados:\n\n";
        arreglopsico.forEach(item => {
            mensaje += `gestion: ${item.gestion}\n`;
            mensaje += `semestre: ${item.semestre}\n`;
            mensaje += `nombre_completo: ${item.nombre_completo}\n`;
            mensaje += `rut-dv : ${item.rutdv}\n`;
            mensaje += `rut_evaluador : ${item.rut_evaluador}\n`;
            mensaje += `fecha_evaluacion: ${item.fecha_evaluacion}\n`;
            mensaje += `resultado: ${item.resultado}\n\n`;
            mensaje += `observacion: ${item.observacion}\n\n`;
            mensaje += `analisis: ${item.resultado}\n\n`;
            mensaje += `conclusion: ${item.observacion}\n\n`;
             }); 
        alert(mensaje);
        titulos=['Gestion','Semestre','Nombre Completo','Rutdv','Rut evaluador','Fecha evaluacion','Resultado','Observacion','Analisis','Conclusion']       
        campos=['gestion','semestre','nombre_completo','rutdv','rut_evaluador','fecha_evaluacion','resultado','observacion','analisis','conclusion']
        cargartabla_listadoevaluaciones(titulos,campos,data.psico);
         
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
/* 
         $.each(data.data, function (key, base) {
          datos.push({ value: base[0], text: base[0] });
        }); */


          lista.forEach((item) => {
            console.log(item)
              // $("#idestablecimiento").append(`<option value="${item.nombre}">${item.nombre}</option>`);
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
