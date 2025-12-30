$(document).ready(function () {

  recuperar_establecimiento();
 
  $("#loading").hide();
  $("#tablaEstudiantes").hide();


 $("#form_generainformes").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var idestablecimiento= formData.get('idestablecimiento');
    const nombre_establecimiento = $("#idestablecimiento option:selected").text();
    var informe = formData.get('idinforme');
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
        $("#tablaEstudiantes").hide();
      }
    
    });
  });

  $("#cerrarVisor").click(function () {
        // Oculta el visor
        $("#visorInforme").hide();
        
        // Limpia el contenido del iframe
        $("#iframeInforme").attr("src", "");

        // (Opcional) Restablecer el formulario
        $("#form_generainformes")[0].reset();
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

$("#selestablecimiento").on("change", function () {

   var formData = new FormData(document.getElementById("form_generainformes"));
   var establecimiento = formData.get('idestablecimiento');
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




});
