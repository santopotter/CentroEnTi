$(document).ready(function () {

  recuperar_establecimiento();
  $("#loading").hide();
  $("#miTabla").hide();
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


 $("#form_listadir").on("submit", async function (e) {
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
      url: "/listado_eval_adir",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#miTablaAdir").show();
        $("#loading").hide();
        arregloadir=data.adir;
        let mensaje = "ados:\n\n";
        arregloadir.forEach(item => {
            mensaje += `gestion: ${item.gestion}\n`;
            mensaje += `semestre: ${item.semestre}\n`;
            mensaje += `nombre_completo: ${item.nombre_completo}\n`;
            mensaje += `rut-dv : ${item.rutdv}\n`;
            mensaje += `rut_evaluador: ${item.rut_evaluador}\n`;
            mensaje += `adir_2025a: ${item.adir_2025a}\n`;
            mensaje += `adir_2025b: ${item.adir_2025b}\n`;

             }); 
       titulos=['Gestión','Semestre','Nombre Completo','Rut', 'Evaluación 2025 A', 'Evaluación 2025 B']       
        campos=['gestion','semestre','nombre_completo','rutdv','adir_2025a','adir_2025b']
        cargartabla_listadoevaluaciones(titulos,campos,data.adir);
              
      if (data.totales) {
        const totales = data.totales
      
              // Eliminar cualquier tfoot previo
              $("#miTablaAdir tfoot").remove();
      
              // Obtener número total de columnas en la tabla
              const totalColumnas = $("#miTablaAdir thead th").length;
      
              // Construir fila de totales
              let filaTotales = '<tfoot><tr>';
              filaTotales += '<td colspan="4"><strong>Totales</strong></td>';
              filaTotales += `<td><strong>${totales.total_adir_2025a ?? 0}</strong></td>`;
              filaTotales += `<td><strong>${totales.total_adir_2025b ?? 0}</strong></td>`;
      
              const columnasUsadas = 4 + 2;
              for (let i = columnasUsadas; i < totalColumnas; i++) {
                filaTotales += "<td></td>";
              }
      
              filaTotales += '</tr></tfoot>';
              $("#miTablaAdir").append(filaTotales);
            }
          },
       error: function (jqXHR) {
        if (jqXHR.status === 401) {
          alert("No existen Datos");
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
