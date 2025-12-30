$(document).ready(function () {

  recuperar_establecimiento();
  recuperar_curso();
  $("#loading").hide();
  $("#miTabla").hide();


 $("#form_listfamilia").on("submit", async function (e) {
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
      url: "/listado_familia",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#miTabla").show();
        $("#loading").hide();
        arregloFamilia=data.familia;
        let mensaje = "familia:\n\n";
        arregloFamilia.forEach(item => {
            mensaje += `Nombre Estudiante: ${item.nombre_completo}\n`;
            mensaje += `Rut: ${item.rutdv}\n`;
            mensaje += `Nombre 1er Apoderado : ${item.nomapoderado1}\n`;
            mensaje += `Nombre 2do Apoderado : ${item.nomapoderado2}\n`;
            mensaje += `Participacion: ${item.participacion}\n`;
            mensaje += `Puntuacion: ${item.puntuacion}\n\n`;
             });
       // alert(mensaje);
        titulos=['Nombre Estudiante','RUT','Nombre 1er Apoderado','Nombre 2do Apoderado','Participacion','Puntuacion','Aspecto Importante','Aspecto Paternal']       
        campos=['nombre_completo','rutdv','nomapoderado1','nomapoderado2','participacion','puntuacion','aspectoimportante','aspectopaternal']
        cargartabla_listadoevaluaciones(titulos,campos,data.familia);
               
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
          $("#idcurso").append(`<option value='9999'>Todas</option>`);

         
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




});
