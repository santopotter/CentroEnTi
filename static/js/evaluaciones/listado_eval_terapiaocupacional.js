$(document).ready(function () {

  recuperar_establecimiento();
  $("#loading").hide();
  $("#miTablatocup").hide();

$("#idestablecimiento").on("change", function () {
  const id = $(this).val();
  if (id) {
    recuperar_curso(id);
  } else {
    // Limpiar select de cursos si se borra la selecci贸n
    $("#idcurso").empty();
    $("#idcurso").append(`<option value="">-- Seleccione una opci贸n --</option>`);
  }
});

 $("#form_terapiaocu").on("submit", async function (e) {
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
      url: "/listado_eval_terapiaocu",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#miTablatocup").show();
        $("#loading").hide();
        arregloterapia=data.terapiaocu;
        let mensaje = "ados:\n\n";
        arregloterapia.forEach(item => {
            mensaje += `gestion: ${item.gestion}\n`;
            mensaje += `semestre: ${item.semestre}\n`;
            mensaje += `nombre_completo: ${item.nombre_completo}\n`;
            mensaje += `rut-dv : ${item.rutdv}\n`;
            mensaje += `tocuptda_2025: ${item.tocuptda_2025}\n`;
            mensaje += `tocutea_2025: ${item.tocutea_2025}\n`;
            mensaje += `tocupdi_2025: ${item.tocupdi_2025}\n`;
            mensaje += `tocupcoc_2025: ${item.tocupcoc_2025}\n`;
             }); 
        titulos=['Gesti贸n','Semestre','Nombre Completo','Rutdv','Evaluaci贸n Terapia Ocupacional TDA 2025','Evaluaci贸n Terapia Ocupacional TEA 2025', 'Evaluaci贸n Terapia Ocupacional DI 2025', 'Evaluaci贸n Terapia Ocupacional OC 2025']       
        campos=['gestion','semestre','nombre_completo','rutdv','tocuptda_2025','tocutea_2025','tocupdi_2025','tocupcoc_2025']
        cargartabla_listadoevaluaciones(titulos,campos,data.terapiaocu);
if (data.totales) {
    const totales = data.totales;

    // Eliminar cualquier tfoot previo para evitar duplicados
    $("#miTablatocup tfoot").remove();

    // Obtener n煤mero total de columnas en la tabla
    const totalColumnas = $("#miTablatocup thead th").length;

    // Construir fila de totales
    let filaTotales = '<tfoot><tr>';
    filaTotales += '<td colspan="4"><strong>Totales</strong></td>';
    filaTotales += `<td><strong>${totales.total_tocuptda_2025 ?? 0}</strong></td>`;
    filaTotales += `<td><strong>${totales.total_tocuptea_2025 ?? 0}</strong></td>`;
    filaTotales += `<td><strong>${totales.total_tocupdi_2025 ?? 0}</strong></td>`;
    filaTotales += `<td><strong>${totales.total_tocupoc_2025 ?? 0}</strong></td>`;

    // Rellenar celdas vac铆as si faltan columnas
    const columnasUsadas = 4 + 4; // colspan 4 + 4 valores
    for (let i = columnasUsadas; i < totalColumnas; i++) {
        filaTotales += "<td></td>";
    }

    filaTotales += '</tr></tfoot>';

    // Insertar al final de la tabla
    $("#miTablatocup").append(filaTotales);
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


function recuperar_establecimiento() {
  $.ajax({
    type: "POST",
    url: "/nombre_establecimiento",
    data: JSON.stringify({}),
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
        $("#idestablecimiento").append(`<option value="">-- Seleccione una opci贸n --</option>`);

        lista.forEach(item => {
          $("#idestablecimiento").append(
            `<option value="${item.id_establecimiento}">${item.nombre}</option>`
          );
        });

        // 頎巾眹 controlar seg煤n la sesi贸n
        if (userEstablecimientoId && userEstablecimientoId !== "null" && parseInt(userEstablecimientoId) > 0) {
          $("#idestablecimiento").val(userEstablecimientoId);
          $("#idestablecimiento").prop("disabled", true); // bloquear solo si > 0
        } else {
          $("#idestablecimiento").prop("disabled", false); // admin o id_establecimiento=0
        }

      } else {
        alert("Error al obtener establecimientos: " + data.mensaje);
      }
    },
    error: function () {
      alert("Error al conectar con el servidor (establecimientos)");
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
         $("#idcurso").append(`<option value="">-- Seleccione una opci贸n --</option>`);
         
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
            alert("Credenciales inv谩lidas");
         } else {
            alert("Error de red o servidor");
         }
      }
   });
}




});
