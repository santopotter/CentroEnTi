$(document).ready(function () {

  recuperar_especilidades();
 
  $("#loading").hide();
  $("#tablaEspecialista").hide();


 $("#form_listespecialistas").on("submit", async function (e) {
    e.preventDefault();


    var formData = new FormData(document.querySelector("form"));
    var especialidad= formData.get('idespecialidad');


    var data = {
      especialidad: especialidad
    }


      $.ajax({
      type: "POST",
      url: "/listado_especialistas",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#tablaEspecialista").show();
        $("#loading").hide();
        arregloEspecialistas=data.especialistas;
        let mensaje = "Especialistas:\n\n";
        arregloEspecialistas.forEach(item => {
            mensaje += `ID: ${item.id_especialista}\n`;
            mensaje += `Nombre: ${item.nombre_completo}\n`;
            mensaje += `RUT: ${item.rut}\n`;
            mensaje += `Especialidad: ${item.dato_parametrico}\n`;
            mensaje += `FechaIngreso: ${item.fecingreso}\n\n`;
             });

        const tbody = $("#tablaEspecialista tbody");
        tbody.empty(); 

        arregloEspecialistas.forEach(item => {
            const fila = `
                <tr>
                    <td>${item.id_especialista}</td>
                    <td>${item.nombre_completo}</td>
                    <td>${item.rut}</td>
                    <td>${item.dato_parametrico}</td>
                    <td>${item.fecingreso}</td>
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
        $("#tablaEspecilistas").hide();
      }
    
    });
  });


function recuperar_especilidades()
{
   $.ajax({
      type: "POST",
      url: "/nombre_especialidades",
      data:  JSON.stringify({}),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show();
      },
      success: function (data) {
          $("#loading").hide();
        if (data.status === "ok") {
           arregloEspecialidad=data.especialidad;
        let mensaje = "especialidad:\n\n";
        arregloEspecialidad.forEach(item => {
            mensaje += `ID: ${item.id_parametrica}\n`;
            mensaje += `Nombre: ${item.nombre}\n`;
            mensaje += `dato: ${item.dato_parametrico}\n`;
            mensaje += `abreviacion: ${item.abreviacion}\n`;
            mensaje += `par_estado: ${item.par_estado}\n\n`;
             });

          const lista = data.especialidad;
          $("#idespecialidad").empty();  
          $("#idespecialidad").append(`<option value=''>-- Seleccione una opción --</option>`);
          $("#idespecialidad").append(`<option value='9999'>Todas</option>`);

          lista.forEach((item) => {
            console.log(item)
                $("#idespecialidad").append(`<option value="${item.id_parametrica}">${item.dato_parametrico}</option>`);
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

