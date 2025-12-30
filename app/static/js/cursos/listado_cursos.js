$(document).ready(function () {

  recuperar_establecimiento();
  $("#loading").hide();
  $("#tablaCursos").hide();
 $("#form_listacursos").on("submit", async function (e) {
    e.preventDefault();

    var formData = new FormData(document.querySelector("form"));
    var establecimiento= formData.get('idestablecimiento');

    var data = {
      establecimiento: establecimiento
    }
   $.ajax({
      type: "POST",
      url: "/lista_curso",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
        $("#loading").show();
      },
      success: function (data) {
        $("#tablaCursos").show();
        $("#loading").hide();
        arregloCursos=data.cursos;
        let mensaje = "Cursos:\n\n";
    
        arregloCursos.forEach(item => {
            mensaje += `ID: ${item.id_curso}\n`;
            mensaje += `Nombre: ${item.sigla}\n`;
            mensaje += `RUT: ${item.descripcion}\n`;
            mensaje += `Fecha Nacimiento: ${item.responsable}\n`;
      
    });

        const tbody = $("#tablaCursos tbody");
        tbody.empty(); 

        arregloCursos.forEach(item => {
            const fila = `
                <tr>
                    <td>${item.id_curso}</td>
                    <td>${item.sigla}</td>
                    <td>${item.descripcion}</td>
                    <td>${item.responsable}</td>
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
        $("#tablaCursos").hide();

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

});
