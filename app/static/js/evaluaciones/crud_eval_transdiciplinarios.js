$(document).ready(function () {

  recuperar_establecimiento();
  recuperar_curso();
  $("#loading").hide();
  $("#miTabla").hide();


 $("#form_listtransdici").on("submit", async function (e) {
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
      url: "/listado_eval_transdici",
      data:  JSON.stringify(data),
      contentType: "application/json; charset=UTF-8",
      dataType: "json",
      beforeSend: function () {
       $("#loading").show(); 
      },
      success: function (data) {
        $("#miTabla").show();
        $("#loading").hide();
        arreglotransdici=data.transdici;
        let mensaje = "ados:\n\n";
        arreglotransdici.forEach(item => {
        item.acciones = `
        <button class="btn btn-info btn-sm btn-ver-estudiante" data-id="${item.id_eval_adir}">Ver</button>
        <button class="btn btn-warning btn-sm btn-editar-estudiante" data-id="${item.id_eval_adir}">Editar</button>
        <button class="btn btn-danger btn-sm btn-eliminar-estudiante" data-id="${item.id_eval_adir}">Eliminar</button>`;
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
            mensaje += `acciones: ${item.acciones}\n\n`;


             }); 

        alert(mensaje);
        let camposHTML = ["acciones"];
       titulos=['Gestion','Semestre','Nombre Completo','Rutdv','Rut evaluador','Fecha evaluacion','Resultado','Observacion','Analisis','Conclusion','Acciones']       
        campos=['gestion','semestre','nombre_completo','rutdv','rut_evaluador','fecha_evaluacion','resultado','observacion','analisis','conclusion','acciones']
        cargartabla_crudevaluaciones(titulos,campos,data.transdici,camposHTML);
              
        
         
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


// Agregar estudiante
$(document).on("click", "#btnAgregarEstudiante", function () {
//  alert("entra aqui agregar")
  cargarModalEstudiante("/estudiantes/agregar", "Agregar Estudiante");

  $("#modalEstudiante").modal("hide").on('hidden.bs.modal', function () {
  $("#modalEstudianteBody").empty(); 
});
 $("#modalEstudiante").hide();
            //$("#form_listestudiantes").submit();  // Recarga tabla
});

// Ver estudiante
$(document).on("click", ".btn-ver-estudiante", function () {
//  alert("entra aqui ver")
  const id = $(this).data("id");
  cargarModalEstudiante("/estudiantes/ver/" + id, "Ver Estudiante");
});

// Editar estudiante
$(document).on("click", ".btn-editar-estudiante", function () {
  const id = $(this).data("id");
  cargarModalEstudiante("/estudiantes/editar/" + id, "Editar Estudiante");
});

// Eliminar estudiante
$(document).on("click", ".btn-eliminar-estudiante", function () {
  const id = $(this).data("id");
  if (confirm("¿Estás seguro de eliminar este estudiante?")) {
    $.post("/estudiantes/eliminar/" + id, function () {
      alert("Estudiante eliminado.");
      $("#form_listestudiantes").submit(); // Recargar listado
    });
  }
});



});





